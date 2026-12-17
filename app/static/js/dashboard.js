document.addEventListener('DOMContentLoaded', async () => {
  try {
    const response = await fetch('/api/charts');
    const data = await response.json();

    // Render Category Breakdown (Doughnut Chart)
    const catCtx = document.getElementById('categoryChart').getContext('2d');
    const catLabels = data.categories.map(c => c.category);
    const catValues = data.categories.map(c => c.total);

    const colors = [
      '#4F46E5', '#06B6D4', '#10B981', '#F59E0B',
      '#EC4899', '#8B5CF6', '#3B82F6', '#64748B'
    ];

    new Chart(catCtx, {
      type: 'doughnut',
      data: {
        labels: catLabels.length > 0 ? catLabels : ['None'],
        datasets: [{
          data: catValues.length > 0 ? catValues : [1],
          backgroundColor: colors.slice(0, Math.max(catLabels.length, 1)),
          borderWidth: 2,
          borderColor: '#ffffff'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'bottom',
            labels: { boxWidth: 12, font: { size: 10 } }
          }
        },
        cutout: '70%'
      }
    });

    // Render Monthly Trends (Bar Chart)
    const trendCtx = document.getElementById('trendChart').getContext('2d');
    const trendLabels = data.trends.map(t => t.month);
    const trendValues = data.trends.map(t => t.total);

    new Chart(trendCtx, {
      type: 'bar',
      data: {
        labels: trendLabels,
        datasets: [{
          label: 'Total Expenses ($)',
          data: trendValues,
          backgroundColor: 'rgba(79, 70, 229, 0.8)',
          borderRadius: 6,
          hoverBackgroundColor: 'rgba(79, 70, 229, 1)'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false }
        },
        scales: {
          y: {
            beginAtZero: true,
            grid: { color: 'rgba(226, 232, 240, 0.6)' },
            ticks: { font: { size: 11 } }
          },
          x: {
            grid: { display: false },
            ticks: { font: { size: 11 } }
          }
        }
      }
    });
  } catch (error) {
    console.error('Failed to initialize charts:', error);
  }
});
