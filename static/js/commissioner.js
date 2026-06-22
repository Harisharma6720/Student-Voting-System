// Refreshes the Election Commissioner's live lists: students authenticated
// and waiting to check in at a booth, and students currently voting.
// Defined in templates/commissioner/panel.html:
//   ACTIVE_JSON_URL, REVOKE_URL_TEMPLATE, CSRF_TOKEN
(function () {
    if (typeof ACTIVE_JSON_URL === 'undefined') return;
    const POLL_MS = 2500;
    const waitingList = document.getElementById('waiting-list');
    const votingNowList = document.getElementById('voting-now-list');

    function waitingCardHTML(session) {
        const revokeUrl = REVOKE_URL_TEMPLATE.replace('/0/', `/${session.id}/`);
        return `
        <div class="card stat-card p-3 d-flex flex-row justify-content-between align-items-center" id="session-${session.id}">
            <div>
                <div class="fw-semibold">${session.student_name}</div>
                <div class="text-muted small">${session.student_id} &middot; ${session.student_class}</div>
            </div>
            <form method="post" action="${revokeUrl}" onsubmit="return confirm('Revoke this authentication?');">
                <input type="hidden" name="csrfmiddlewaretoken" value="${CSRF_TOKEN}">
                <button class="btn btn-sm btn-outline-danger"><i class="bi bi-x-circle"></i> Revoke</button>
            </form>
        </div>`;
    }

    function votingNowCardHTML(session) {
        return `
        <div class="card stat-card p-3" id="session-${session.id}">
            <div class="fw-semibold">${session.student_name}</div>
            <div class="text-muted small">${session.student_id} &middot; at ${session.booth_name}</div>
        </div>`;
    }

    async function refresh() {
        try {
            const res = await fetch(ACTIVE_JSON_URL, { headers: { 'X-Requested-With': 'XMLHttpRequest' } });
            if (!res.ok) return;
            const data = await res.json();

            waitingList.innerHTML = data.waiting.length
                ? data.waiting.map(waitingCardHTML).join('')
                : '<p id="waiting-empty" class="text-muted">No one waiting right now.</p>';

            votingNowList.innerHTML = data.voting_now.length
                ? data.voting_now.map(votingNowCardHTML).join('')
                : '<p id="voting-now-empty" class="text-muted">No one voting right now.</p>';
        } catch (err) {
            // Keep the existing view if the network hiccups.
        }
        setTimeout(refresh, POLL_MS);
    }

    setTimeout(refresh, POLL_MS);
})();