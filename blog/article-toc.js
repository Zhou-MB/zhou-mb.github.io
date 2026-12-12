// The narrow layout uses a drawer over the article instead of a separate column.
const toc = document.querySelector('.article-toc');
if (toc) {
  const narrow = matchMedia('(max-width: 600px)');
  const setLayout = () => { toc.open = !narrow.matches; };
  setLayout();
  narrow.addEventListener('change', setLayout);

  document.addEventListener('click', (event) => {
    if (!narrow.matches || !toc.open) return;
    if (!toc.contains(event.target) || event.target.closest('a')) toc.open = false;
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && narrow.matches && toc.open) {
      toc.open = false;
      toc.querySelector('summary').focus();
    }
  });
}
