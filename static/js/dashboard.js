// Drives the live results dashboard.
// Defined in templates/dashboard/live.html: DATA_URL, REFRESH_MS
(function () {
    if (typeof DATA_URL === 'undefined') return;

    const palette = ['#2541b2', '#2a9d8f', '#ffb703', '#e63946', '#8338ec', '#fb5607', '#3a86ff', '#06d6a0'];

    let categoryChart, boothChart, candidateChart;

    function escapeHtml(str) {
        return String(str).replace(/[&<>"']/g, (s) => ({
            '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
        }[s]));
    }

    function buildCategoryChart(categories) {
        const ctx = document.getElementById('categoryChart');
        const labels = categories.map(c => c.name);
        const data = categories.map(c => c.vote_count);
        if (categoryChart) {
            categoryChart.data.labels = labels;
            categoryChart.data.datasets[0].data = data;
            categoryChart.update();
            return;
        }
        categoryChart = new Chart(ctx, {
            type: 'bar',
            data: { labels, datasets: [{ label: 'Votes', data, backgroundColor: palette[0] }] },
            options: { responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } },
        });
    }

    function buildBoothChart(booths) {
        const ctx = document.getElementById('boothChart');
        const labels = booths.map(b => b.name);
        const data = booths.map(b => b.votes_cast);
        if (boothChart) {
            boothChart.data.labels = labels;
            boothChart.data.datasets[0].data = data;
            boothChart.update();
            return;
        }
        boothChart = new Chart(ctx, {
            type: 'doughnut',
            data: { labels, datasets: [{ data, backgroundColor: palette }] },
            options: { responsive: true },
        });
    }

    function buildCandidateChart(candidates) {
        const ctx = document.getElementById('candidateChart');
        const labels = candidates.map(c => `${c.name} (${c.category})`);
        const data = candidates.map(c => c.vote_count);
        if (candidateChart) {
            candidateChart.data.labels = labels;
            candidateChart.data.datasets[0].data = data;
            candidateChart.update();
            return;
        }
        candidateChart = new Chart(ctx, {
            type: 'bar',
            data: { labels, datasets: [{ label: 'Votes', data, backgroundColor: palette[1] }] },
            options: {
                indexAxis: 'y',
                responsive: true,
                plugins: { legend: { display: false } },
                scales: { x: { beginAtZero: true, ticks: { precision: 0 } } },
            },
        });
    }

    function categoryTableHTML(cat) {
        const rows = cat.candidates.length
            ? cat.candidates.map((cand) => {
                const trophy = cand.is_leading ? ' <i class="bi bi-trophy-fill text-warning"></i>' : '';
                const rowClass = cand.is_leading ? 'table-success' : '';
                return `<tr class="${rowClass}">
                    <td>${escapeHtml(cand.name)}${trophy}</td>
                    <td class="text-end fw-semibold">${cand.vote_count}</td>
                    <td class="text-end text-muted">${cand.pct_of_category}%</td>
                </tr>`;
            }).join('')
            : '<tr><td colspan="3" class="text-muted text-center">No candidates in this category.</td></tr>';

        return `
        <div class="mb-4">
            <div class="d-flex justify-content-between align-items-center mb-2">
                <h6 class="text-primary mb-0">${escapeHtml(cat.name)}</h6>
                <span class="badge bg-dark">${cat.vote_count} total vote${cat.vote_count === 1 ? '' : 's'}</span>
            </div>
            <div class="table-responsive">
                <table class="table table-sm table-hover align-middle mb-0">
                    <thead>
                        <tr><th>Candidate</th><th class="text-end">Votes</th><th class="text-end">% of Category</th></tr>
                    </thead>
                    <tbody>${rows}</tbody>
                </table>
            </div>
        </div>`;
    }

    function buildResultsTable(categories) {
        const container = document.getElementById('resultsTable');
        if (!container) return;
        container.innerHTML = categories.length
            ? categories.map(categoryTableHTML).join('')
            : '<p class="text-muted text-center py-4">No categories yet.</p>';
    }

    async function refresh() {
        try {
            const res = await fetch(DATA_URL, { headers: { 'X-Requested-With': 'XMLHttpRequest' } });
            if (!res.ok) return;
            const data = await res.json();

            document.getElementById('stat-total-votes').textContent = data.total_votes;
            document.getElementById('stat-students-voted').textContent = data.students_who_voted;
            document.getElementById('stat-total-students').textContent = data.total_students;
            document.getElementById('stat-turnout').textContent = data.turnout_pct + '%';

            buildCategoryChart(data.categories);
            buildBoothChart(data.booths);
            buildCandidateChart(data.candidates);
            buildResultsTable(data.categories);
        } catch (err) {
            // Keep showing the last successful render if a refresh fails.
        }
        setTimeout(refresh, REFRESH_MS);
    }

    refresh();
})();