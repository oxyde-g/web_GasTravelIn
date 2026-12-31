(function () {
  function escapeHtml(value) {
    return String(value ?? '').replace(/[&<>"']/g, (ch) => ({
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#39;',
    })[ch]);
  }

  function setButtonLoading(button, loading, loadingText) {
    if (!button) return;

    if (loading) {
      if (button.dataset.originalHtml === undefined) {
        button.dataset.originalHtml = button.innerHTML;
        button.dataset.originalDisabled = button.disabled ? '1' : '0';
      }
      button.disabled = true;
      button.classList.add('is-loading');
      button.setAttribute('aria-busy', 'true');
      button.innerHTML =
        '<span class="btn-spinner" aria-hidden="true"></span>' +
        '<span>' + escapeHtml(loadingText || 'Memproses...') + '</span>';
      return;
    }

    button.classList.remove('is-loading');
    button.removeAttribute('aria-busy');
    if (button.dataset.originalHtml !== undefined) {
      button.innerHTML = button.dataset.originalHtml;
      delete button.dataset.originalHtml;
    }
    if (button.dataset.originalDisabled !== undefined) {
      button.disabled = button.dataset.originalDisabled === '1';
      delete button.dataset.originalDisabled;
    }
  }

  function showMessage(element, message) {
    if (!element) return;
    element.textContent = message || '';
    element.hidden = false;
  }

  function hideMessage(element) {
    if (!element) return;
    element.textContent = '';
    element.hidden = true;
  }

  window.GasUI = {
    escapeHtml,
    setButtonLoading,
    showMessage,
    hideMessage,
  };
})();
