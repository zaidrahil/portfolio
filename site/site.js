const menu = document.querySelector('.menu');

if (menu) {
  const toggle = menu.querySelector('summary');
  document.addEventListener('click', event => {
    if (menu.open && (!menu.contains(event.target) || event.target.closest('nav a'))) {
      menu.open = false;
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.open) {
      menu.open = false;
      toggle.focus();
    }
  });
}

const opening = document.querySelector('.portrait-opening');
const motion = window.matchMedia('(prefers-reduced-motion: no-preference)');

if (opening && motion.matches) {
  const quote = document.querySelector('#quote');
  const work = document.querySelector('#work');
  const mast = document.querySelector('.mast');
  const stage = work.querySelector('.work-stage');
  const drafts = [...work.querySelectorAll('.proof input')];
  const compare = drafts.length === 2 && stage.querySelector('.draft-notes');
  if (compare) work.classList.add('scroll-drafts');
  let previousChapter;
  if (compare) {
    work.addEventListener('change', event => {
      if (drafts.includes(event.target)) {
        stage.dataset.chapter = event.target === drafts[0] ? 'first' : 'revision';
      }
    });
  }
  let frame;

  function clamp(value) {
    return Math.min(1, Math.max(0, value));
  }

  function renderScroll() {
    const top = mast.offsetHeight;
    const travel = Math.max(1, window.innerHeight - top);
    const quoteTop = quote.getBoundingClientRect().top;
    const workTop = work.getBoundingClientRect().top;
    const quoteProgress = clamp((window.innerHeight - quoteTop) / travel);
    const workProgress = clamp((window.innerHeight - workTop) / travel);
    opening.style.setProperty('--scroll-away', quoteProgress);
    quote.style.setProperty('--quote-in', quoteProgress);
    quote.style.setProperty('--quote-out', workProgress);
    work.style.setProperty('--work-in', workProgress);
    mast.classList.toggle('light', quoteTop <= top + 54);

    if (compare) {
      const runway = Math.max(1, work.offsetHeight - stage.offsetHeight);
      const progress = clamp((top - workTop) / runway);
      const chapter = progress < 0.29 ? 'first' : progress < 0.65 ? 'decision' : 'revision';
      work.style.setProperty('--draft-progress', progress);
      // Manual selection holds until scrolling crosses a chapter boundary.
      if (chapter !== previousChapter) {
        stage.dataset.chapter = chapter;
        drafts[chapter === 'revision' ? 1 : 0].checked = true;
        previousChapter = chapter;
      }
    }
    frame = undefined;
  }
  function queueRender() {
    if (frame === undefined) frame = window.requestAnimationFrame(renderScroll);
  }

  window.addEventListener('scroll', queueRender, { passive: true });
  window.addEventListener('resize', queueRender);
  renderScroll();

}

if (motion.matches && !CSS.supports('animation-timeline: view()') && 'IntersectionObserver' in window) {
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        entry.target.classList.add('enter');
        observer.unobserve(entry.target);
      }
    }
  }, { threshold: 0.18 });

  document.querySelectorAll('[data-reveal]').forEach(element => observer.observe(element));
}
