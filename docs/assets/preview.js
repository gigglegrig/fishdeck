(() => {
  const link = document.querySelector('.watch');
  const dialog = document.querySelector('#preview');
  if (!dialog?.showModal) return; // The ordinary video link still works.
  const video = dialog.querySelector('video');
  link.setAttribute('aria-haspopup','dialog');
  link.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    dialog.showModal();
    video.play().catch(() => {}); // Leave native controls available.
  });
  dialog.addEventListener('click', event => {
    if (event.target === dialog) {
      const box = dialog.getBoundingClientRect();
      if (event.clientX < box.left || event.clientX > box.right ||
          event.clientY < box.top || event.clientY > box.bottom) dialog.close();
    }
  });
  dialog.addEventListener('close', () => {
    video.pause();
    if (video.readyState) video.currentTime = 0;
    link.focus({preventScroll:true});
  });
})();
