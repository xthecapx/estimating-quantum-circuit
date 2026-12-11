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
  ink: "#173631",
  muted: "#506a64",
  teal: "#087363",
  capture: "#c44d16",
  trust: "#b57410",
  review: "#087363",
  // Okabe-Ito colorblind-safe series palette matching paper figures
  vermilion: "#D55E00",
  purple: "#CC79A7",
  blue: "#0072B2",
  sky: "#56B4E9",
  green: "#009E73",
  amber: "#E69F00",
  gray: "#6B7B76",
  indigo: "#332288",
  edge: "#c7d5ce",
};

export const theme = {
  textStyle: { fontFamily: "system-ui, -apple-system, sans-serif", color: palette.ink },
};
