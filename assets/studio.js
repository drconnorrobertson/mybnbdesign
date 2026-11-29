const toggle = document.querySelector('.mobile-toggle');
const navigation = document.getElementById('studio-nav');

if (toggle && navigation) {
  function setNavigation(open) {
    navigation.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
  }

  toggle.addEventListener('click', () => {
    setNavigation(toggle.getAttribute('aria-expanded') !== 'true');
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && navigation.classList.contains('open')) {
      setNavigation(false);
      toggle.focus();
    }
  });

  document.addEventListener('click', (event) => {
    if (!navigation.contains(event.target) && !toggle.contains(event.target)) {
      setNavigation(false);
    }
  });

  window.matchMedia('(max-width: 960px)').addEventListener('change', () => {
    setNavigation(false);
  });
}
