// Classic script. Read JPEG marker headers and selected Exif directory entries
// locally. Never request the pixel stream, embedded thumbnail or GPS values.
(() => {
  'use strict';

  function check(valid) {
    if (!valid) throw new RangeError('Malformed photo header');
  }

  function captureTime(bytes) {
    const raw = String.fromCharCode(...new Uint8Array(bytes.buffer));
    const match = /^(\d{4}):(\d{2}):(\d{2}) (\d{2}:\d{2}:\d{2})\0$/.exec(raw);
    if (!match || match[1] === '0000') return null;
    // Validate the calendar without interpreting the camera clock as local time.
    const stamp = match[1] + '-' + match[2] + '-' + match[3] + 'T' + match[4];
    const parsed = new Date(stamp + 'Z');
    return Number.isFinite(parsed.valueOf()) && parsed.toISOString().startsWith(stamp)
      ? stamp.replace('T', ' ') : null;
  }

  async function readExif(read, base, end, result) {
    // TIFF offsets are relative to its byte-order mark inside this APP1 only.
    const within = (offset, size) => offset >= 8 && base + offset + size <= end;
    check(base + 8 <= end);
    const header = await read(base, 8);
    const little = header.getUint16(0) === 0x4949;
    check((little || header.getUint16(0) === 0x4d4d) && header.getUint16(2, little) === 42);

    const visited = new Set();
    async function directory(offset) {
      check(!visited.has(offset) && within(offset, 2));
      visited.add(offset);
      const count = (await read(base + offset, 2)).getUint16(0, little);
      check(count <= 1024 && within(offset, 2 + count * 12 + 4));
      const entries = await read(base + offset + 2, count * 12);
      return (tag, type, length) => {
        let value = null;
        for (let i = 0; i < entries.byteLength; i += 12) {
          if (entries.getUint16(i, little) !== tag) continue;
          check(value === null && entries.getUint16(i + 2, little) === type &&
            entries.getUint32(i + 4, little) === length);
          value = entries.getUint32(i + 8, little);
        }
        return value;
      };
    }

    const main = await directory(header.getUint32(4, little));
    const exif = main(0x8769, 4, 1);
    const gps = main(0x8825, 4, 1);
    const photo = exif === null ? main : await directory(exif);
    const date = photo(0x9003, 2, 20); // DateTimeOriginal, never file modification time
    if (date !== null) {
      check(within(date, 20));
      result.date ??= captureTime(await read(base + date, 20));
    }
    if (gps !== null) {
      const location = await directory(gps);
      const latitude = location(2, 5, 3);
      const longitude = location(4, 5, 3);
      if (latitude !== null || longitude !== null) {
        // A partial pair is inconclusive. Don't report it as "no GPS".
        check(within(latitude, 24) && within(longitude, 24));
        result.hasGPS = true;
      }
    }
  }

  window.checkCatchPhoto = async function checkCatchPhoto(file) {
    const empty = status => ({ status, date: null, hasGPS: false });
    try {
      let remaining = 128 * 1024;
      async function read(start, size) {
        remaining -= size;
        check(remaining >= 0 && start + size <= file.size && start + size <= 2 * 1024 * 1024);
        const bytes = await file.slice(start, start + size).arrayBuffer();
        check(bytes.byteLength === size);
        return new DataView(bytes);
      }

      if ((await read(0, 2)).getUint16(0) !== 0xffd8) return empty('unsupported');
      const result = empty('ok');
      let start = 2;
      let frame = false;
      for (let n = 0; n < 128; n++) {
        const segment = await read(start, 4);
        check(segment.getUint8(0) === 0xff);
        const marker = segment.getUint8(1);
        if (marker === 0xff) { start++; continue; } // fill byte
        check(marker >= 0xc0 && (marker < 0xd0 || marker > 0xd9));
        const size = segment.getUint16(2);
        const end = start + 2 + size;
        check(size >= 2 && end <= file.size);
        if (marker === 0xda) { // SOS, stop before compressed image data
          check(frame && size >= 8 && end + 3 <= file.size);
          return result;
        }
        if (marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker)) {
          check(size >= 11);
          frame = true;
        }
        if (marker === 0xe1 && size >= 8) {
          const prefix = await read(start + 4, 6);
          if (prefix.getUint32(0) === 0x45786966) { // Exif\0\0
            check(prefix.getUint16(4) === 0);
            await readExif(read, start + 10, end, result);
          }
        }
        start = end;
      }
    } catch {
      // Truncation, read failures and over-budget headers are inconclusive.
    }
    return empty('unreadable');
  };
})();
