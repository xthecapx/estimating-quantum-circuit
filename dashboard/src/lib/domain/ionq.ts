import type { IonqValidation } from "../data/types";
import { palette, type EChartsCoreOption } from "../charts/echarts";

export function ionqGroups(data: IonqValidation, target: string) {
  const groups = [
    { title: "Enterprise · prospective", planned: data.planned, keys: ["new", "extrapolation"] },
    { title: "Forte-1 · known circuits", planned: 5, keys: ["seen_config"] },
    { title: "Forte-1 · unseen circuits", planned: 3, keys: ["unseen_config"] },
  ];
  return groups.map(group => {
    const points = data.points.filter(p => group.keys.includes(p.group))
      .sort((a, b) => a.width - b.width || a.config.localeCompare(b.config));
    const errors = points.map(p => Math.abs(p.observed[target] - p.predicted[target]));
    return { ...group, points, mae: errors.length ? errors.reduce((a, b) => a + b) / errors.length : null };
  });
}

export function ionqChart(points: IonqValidation["points"], target: string): EChartsCoreOption {
  return {
    grid: { left: 115, right: 20, bottom: 26, top: 6 },
    tooltip: { trigger: "axis", renderMode: "richText", confine: true },
    xAxis: { type: "value", min: 0, max: 1, splitNumber: 4 },
    yAxis: {
      type: "category", inverse: true, axisTick: { show: false }, axisLabel: { interval: 0, fontSize: 11 },
      data: points.map(p => p.config + " · " + p.width + "q"),
    },
    series: [
      { type: "bar", name: "Predicted", barWidth: 8, itemStyle: { color: palette.blue },
        data: points.map(p => p.predicted[target]) },
      { type: "bar", name: "Observed", barWidth: 8, itemStyle: { color: palette.accent },
        data: points.map(p => p.observed[target]) },
    ],
  };
}
