(() => {
  const file = document.querySelector('#photo');
  const result = document.querySelector('#result');
  if (!file || !result || !window.checkCatchPhoto || !Blob.prototype.arrayBuffer) return;
  const zh = document.documentElement.lang.startsWith('zh');
  const t = (en, cn) => zh ? cn : en;
  const unreadable = t('Couldn’t read the photo. Try an original JPEG.', '读不到照片信息，换一张 JPEG 原图试试。');
  let turn = 0;
  file.addEventListener('change', async () => {
    const id = ++turn;
    const selected = file.files[0];
    file.value = '';
    if (!selected) return;
    result.textContent = t('Checking…', '正在检查…');
    try {
      const {status, date, hasGPS} = await window.checkCatchPhoto(selected);
      if (turn !== id) return;
      if (status !== 'ok') {
        result.textContent = status === 'unsupported'
          ? t('Choose a JPEG photo (.jpg or .jpeg).', '请选择 JPEG 格式的照片（.jpg 或 .jpeg）。') : unreadable;
        return;
      }
      const capture = date || t('No EXIF capture time found', '未检测到 EXIF 拍摄时间');
      const gps = hasGPS ? t('EXIF GPS tags found', '检测到 EXIF 定位') : t('No EXIF GPS tags found', '未检测到 EXIF 定位');
      result.textContent = capture + ' · ' + gps;
    } catch {
      if (id === turn) result.textContent = unreadable;
    }
  });
  file.closest('.checker').hidden = false;
})();
