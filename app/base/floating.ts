export function getAppFloatingPadding(reference: Element) {
  if (reference.closest('.modal-root')) return 12

  const header = document.querySelector('.mobile-header')
  const navigation = document.querySelector('.mobile-bottom-nav')
  return {
    top: (header?.getBoundingClientRect().bottom ?? 0) + 12,
    right: 12,
    bottom: (navigation?.getBoundingClientRect().height ?? 0) + 12,
    left: 12,
  }
}
