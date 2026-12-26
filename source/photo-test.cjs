// node --test source/photo-test.cjs
// Both JPEGs are format conversions of existing OhMyCatch illustrations in
// gigglegrig/fishapp at 103897a525a7d222ba0fa310a8d694acadf29dd5.
// Sources in assets/fishdeck/species/source/starter_core/ (SHA-256):
// rainbow_trout-codex-v1.png 1ad9871742948e6538cc46e54fa3a9590bf9b7dca36c8dbb5219c533809029e2
// bluegill-codex-v1.png      2d5817129c3778656d7b9cfd027bc177aec0ef5b1d3d9e3e66d86a3f52638a0f
// Original art log: docs/verification/m2.5/M2.5-T7C/artifacts/prompt_log_starter_core_batch_01.md
// sips -s format jpeg -s formatOptions 85, then ExifTool 13.55 -all= and
// synthetic tags only. The mapped example uses Toronto's public CN Tower
// (43.6426 N, 79.3871 W). Neither date nor location describes an actual catch.
const test = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { runInNewContext } = require('node:vm');

const asset = name => readFileSync(join(__dirname, '../docs/assets', name));
const dated = asset('sample-dated.jpg');
const mapped = asset('sample-mapped.jpg');
const tail = bytes => 4 + bytes.readUInt16BE(4); // end of these fixtures' first APP1
const plain = Buffer.concat([mapped.subarray(0, 2), mapped.subarray(tail(mapped))]);
const window = {};
runInNewContext(asset('photo.js').toString(), { window }); // no DOM, network or storage APIs
const ok = (date = null, hasGPS = false) => ({ status: 'ok', date, hasGPS });
const unreadable = { status: 'unreadable', date: null, hasGPS: false };
const expected = ok('2025-07-20 16:45:00', true);

async function verify(input, outcome) {
  const file = Buffer.isBuffer(input) ? new Blob([input], { type: 'image/jpeg' }) : input;
  const result = await window.checkCatchPhoto(file);
  assert.deepEqual({ ...result }, outcome);
}

test('little-endian time, big-endian time and location, no coordinate fields', async () => {
  assert.equal(dated.toString('ascii', 12, 14), 'II');
  assert.equal(mapped.toString('ascii', 12, 14), 'MM');
  await verify(dated, ok('2025-06-14 07:30:00'));
  await verify(mapped, expected);
});

test('even a very large file only needs headers, never pixels or coordinate payloads', async () => {
  const startOfScan = mapped.indexOf(Buffer.from([0xff, 0xda]));
  const ranges = [];
  await verify({
    size: 2 ** 40,
    slice(start, end) {
      ranges.push([start, end]);
      return new Blob([mapped.subarray(start, end)]);
    }
  }, expected);
  // In our fixture the final two 24-byte RATIONAL triplets end the APP1.
  assert.ok(ranges.every(([a, b]) => b <= tail(mapped) - 48 || a >= tail(mapped)));
  assert.ok(ranges.every(([, b]) => b <= startOfScan + 4));
  assert.ok(ranges.reduce((total, [a, b]) => total + b - a, 0) < 256);
});

test('a real JPEG without Exif is readable, and a file timestamp is not a capture date', async () => {
  await verify(new File([plain], 'photo.jpg', { lastModified: 1234567890 }), ok());
  const edited = Buffer.from(mapped);
  edited.writeUInt16BE(0x9004, 180); // DateTimeDigitized only
  await verify(edited, ok(null, true));
});

test('walk past APP0, non-Exif APP1 and fill bytes, including multiple metadata segments', async () => {
  const extra = Buffer.from('ffffe000064a464946ffe100086e6f74657869', 'hex');
  await verify(Buffer.concat([plain.subarray(0, 2), extra, mapped.subarray(2)]), expected);
  await verify(Buffer.concat([dated.subarray(0, tail(dated)), mapped.subarray(2)]),
    ok('2025-06-14 07:30:00', true));
});

test('check calendar dates, retain the camera clock, never echo arbitrary strings', async () => {
  for (const [raw, result] of [
    ['2024:02:29 23:59:59', '2024-02-29 23:59:59'],
    ['2025:02:29 00:00:00', null],
    ['2025:12:31 24:00:00', null],
    ['    :  :     :  :  ', null],
    ['<b>private data</b>', null],
  ]) {
    const copy = Buffer.from(mapped);
    copy.write(raw, copy.indexOf('2025:07:20'));
    await verify(copy, ok(result, true));
  }
});

test('a GPS directory without coordinates is different from an incomplete pair', async () => {
  const copy = Buffer.from(mapped);
  copy.writeUInt16BE(3, 240); // only version, reference and latitude remain
  await verify(copy, unreadable);
  copy.writeUInt16BE(1, 240); // version only
  await verify(copy, ok(expected.date));
});

test('corrupt, cyclic, out-of-range and truncated headers never return a negative GPS finding', async () => {
  for (const [offset, data] of [
    [4, '0001'], [12, '1234'], [14, '1111'], [16, 'ffffffff'], [20, 'ffff'],
    [66, '00000008'], [66, '0000009a'], [188, '00000155'], [274, 'ffffffff'],
  ]) {
    const copy = Buffer.from(mapped);
    copy.write(data, offset, 'hex');
    await verify(copy, unreadable);
  }
  for (const cut of [0, 1, 2, 18, tail(mapped), 451, 953]) {
    await verify(mapped.subarray(0, cut), unreadable);
  }
});

test('ignore MIME spoofing and handle file read failures without leaking exceptions', async () => {
  await verify(Buffer.from('89504e470d0a1a0a', 'hex'), { ...unreadable, status: 'unsupported' });
  await verify({ size: 1024, slice() { throw new Error('private filename'); } }, unreadable);
  await verify(null, unreadable);
});

test('bound the number of segments scanned and the total header span', async () => {
  const prefix = mapped.subarray(0, 2);
  const rest = mapped.subarray(2);
  for (const [length, count] of [[2, 130], [65535, 33]]) {
    const segment = Buffer.alloc(length + 2);
    segment.writeUInt16BE(0xffe2);
    segment.writeUInt16BE(length, 2);
    await verify(Buffer.concat([prefix, ...Array(count).fill(segment), rest]), unreadable);
  }
});
