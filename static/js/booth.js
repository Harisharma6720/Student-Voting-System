// Polls the server while the student waits for Election Commissioner approval.
// Defined in templates/booth/waiting.html: STATUS_URL, VOTE_URL, ENTRY_URL
(function () {
    if (typeof STATUS_URL === 'undefined') return;

    const POLL_MS = 2000;

    async function poll() {
        try {
            const res = await fetch(STATUS_URL, { headers: { 'X-Requested-With': 'XMLHttpRequest' } });
            if (!res.ok) return;
            const data = await res.json();

            if (data.status === 'ACTIVE') {
                window.location.href = VOTE_URL;
                return;
            }
            if (data.status === 'REJECTED' || data.status === 'CLOSED') {
                window.location.href = ENTRY_URL;
                return;
            }
        } catch (err) {
            // Network hiccup - keep polling silently.
        }
        setTimeout(poll, POLL_MS);
    }

    setTimeout(poll, POLL_MS);
})();
