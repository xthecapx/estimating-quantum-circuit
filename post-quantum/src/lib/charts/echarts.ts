/** Tree-shaken ECharts 6 registry matching dashboard conventions + Okabe-Ito colorblind-safe palette. */
import { BarChart, CustomChart, LineChart, ScatterChart } from "echarts/charts";
import {
  GridComponent,
  LegendComponent,
  MarkAreaComponent,
  MarkLineComponent,
  TooltipComponent,
} from "echarts/components";
import * as echarts from "echarts/core";
import { SVGRenderer } from "echarts/renderers";

echarts.use([
  BarChart,
  CustomChart,
  LineChart,
  ScatterChart,
  GridComponent,
  LegendComponent,
  MarkAreaComponent,
  MarkLineComponent,
  TooltipComponent,
  SVGRenderer,
]);

export { echarts };
export type { EChartsCoreOption, EChartsType } from "echarts/core";

export const palette = {
  ink: "#1e293b",
  muted: "#475569",
  teal: "#2546d8",
  capture: "#c2410c",
  trust: "#b45309",
  review: "#0f766e",
  // Okabe-Ito colorblind-safe series palette matching paper figures
  vermilion: "#D55E00",
  purple: "#CC79A7",
  blue: "#0072B2",
  sky: "#56B4E9",
  green: "#009E73",
  amber: "#E69F00",
  gray: "#64748b",
  indigo: "#332288",
  edge: "#cbd5e1",
};

export const theme = {
  textStyle: { fontFamily: "system-ui, -apple-system, sans-serif", color: palette.ink },
};
