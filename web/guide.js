const video = document.getElementById('assembly-video');
const jump = document.getElementById('jump-exploded');

function enableExplosionJump() {
  jump.hidden = false;
  jump.addEventListener('click', () => {
    video.pause();
    video.currentTime = 10.75;
    video.focus({ preventScroll: true });
  });
}

if (video.readyState >= 1) enableExplosionJump();
else video.addEventListener('loadedmetadata', enableExplosionJump, { once: true });

for (const item of document.querySelectorAll('.checklist input')) {
  const key = `extractor-v2:${item.id}`;
  try {
    item.checked = localStorage.getItem(key) === 'true';
    item.addEventListener('change', () => {
      try { localStorage.setItem(key, String(item.checked)); } catch { /* Storage may be unavailable. */ }
    });
  } catch { /* The checklist still works without storage. */ }
}

const chapters = [...document.querySelectorAll('.sidebar a')];
function markChapter() {
  for (const link of chapters) {
    if (link.hash === location.hash) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
}
window.addEventListener('hashchange', markChapter);
markChapter();
