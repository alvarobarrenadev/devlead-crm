/* Renders Chart.js charts from data embedded with json_script (no inline JS data).
   Each .chart[data-chart-source] container keeps its table as the accessible
   alternative; the canvas is only shown when the chart actually rendered. */
(function () {
  "use strict";
  if (typeof window.Chart === "undefined") return;

  const styles = getComputedStyle(document.documentElement);
  const token = (name, fallback) => styles.getPropertyValue(name).trim() || fallback;

  const valueLabels = {
    id: "valueLabels",
    afterDatasetsDraw(chart) {
      const { ctx } = chart;
      ctx.save();
      ctx.font = "700 12.5px " + token("--font-sans", "sans-serif");
      ctx.fillStyle = token("--color-primary-deep", "#3730A3");
      ctx.textAlign = "center";
      chart.getDatasetMeta(0).data.forEach((bar, index) => {
        ctx.fillText(String(chart.data.datasets[0].data[index]), bar.x, bar.y - 6);
      });
      ctx.restore();
    },
  };

  document.querySelectorAll(".chart[data-chart-source]").forEach((container) => {
    const source = document.getElementById(container.dataset.chartSource);
    const canvas = container.querySelector("canvas");
    if (!source || !canvas) return;
    const data = JSON.parse(source.textContent);
    const ctx = canvas.getContext("2d");
    const gradient = ctx.createLinearGradient(0, 0, 0, 220);
    gradient.addColorStop(0, token("--color-primary-lighter", "#A5B4FC"));
    gradient.addColorStop(1, token("--color-primary-light", "#C7D2FE"));

    new window.Chart(canvas, {
      type: "bar",
      data: {
        labels: data.labels,
        datasets: [
          {
            data: data.values,
            backgroundColor: gradient,
            borderRadius: { topLeft: 5, topRight: 5 },
            borderSkipped: "bottom",
            maxBarThickness: 44,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: false,
        layout: { padding: { top: 22 } },
        plugins: { legend: { display: false }, tooltip: { enabled: true } },
        scales: {
          x: { grid: { display: false }, border: { display: false } },
          y: { display: false, beginAtZero: true, suggestedMax: 1 },
        },
      },
      plugins: [valueLabels],
    });
    container.classList.add("chart--ready");
  });
})();
