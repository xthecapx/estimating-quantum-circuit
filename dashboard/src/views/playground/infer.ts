/**
 * Pure-TypeScript inference engine for serialized QAQS quality and cost models.
 * Supports SimpleImputer, StandardScaler, Ridge/RidgeCV, RBF SVR, DecisionTree,
 * RandomForest, GradientBoostingRegressor, LightGBM, XGBoost, and StackingRegressor.
 */

export interface JsSklearnTree {
  feature: number[];
  threshold: number[];
  left: number[];
  right: number[];
  value: number[];
}

export interface JsLgbmTree {
  feature: number[];
  threshold: number[];
  left: number[];
  right: number[];
  defaultLeft: number[];
  value: number[];
}

export interface JsXgbTree {
  feature: number[];
  threshold: number[];
  yes: number[];
  no: number[];
  missing: number[];
  value: number[];
}

export type JsStep =
  | { kind: "pipeline"; steps: JsStep[] }
  | { kind: "imputer"; medians: number[] }
  | { kind: "scaler"; mean: number[]; scale: number[] }
  | { kind: "ridge"; intercept: number; coef: number[] }
  | { kind: "svr"; intercept: number; gamma: number; dualCoef: number[]; sv: number[][] }
  | ({ kind: "tree" } & JsSklearnTree)
  | { kind: "rf"; trees: JsSklearnTree[] }
  | { kind: "gbr"; init: number; lr: number; trees: JsSklearnTree[] }
  | { kind: "lgbm"; trees: JsLgbmTree[] }
  | { kind: "xgb"; baseScore: number; trees: JsXgbTree[] }
  | { kind: "stacking"; estimators: JsStep[]; final: JsStep };

export interface PlaygroundFeatureStat {
  feature: string;
  label: string;
  category: string;
  isChipIndicator: boolean;
  integer: boolean;
  min: number;
  p10: number;
  median: number;
  p90: number;
  max: number;
}

export interface PlaygroundPreset {
  id: string;
  algorithm: string;
  config: string;
  label: string;
  backend: string;
  width: number;
  twoQubitGates: number;
  values: Record<string, number | null>;
  observed: Record<string, number | null>;
}

export interface PlaygroundTargetMeta {
  file: string;
  modelName: string;
  modelLabel: string;
  featureCount: number;
  cvR2: number | null;
  cvMae: number | null;
  h1Verdict: "pass" | "inconclusive" | "fail" | null;
}

export interface PlaygroundScopeMeta {
  scope: string;
  regime: string;
  label: string;
  trainJobs: number;
  hasChipSelector: boolean;
  chips: string[];
  features: PlaygroundFeatureStat[];
  presets: PlaygroundPreset[];
  targets: Record<string, PlaygroundTargetMeta>;
}

export interface PlaygroundManifest {
  schemaVersion: number;
  manifestHash: string;
  scopes: PlaygroundScopeMeta[];
  costModelFile: string;
}

export interface QualityModelArtifact {
  schemaVersion: number;
  scope: string;
  target: string;
  regime: string;
  modelName: string;
  modelLabel: string;
  features: string[];
  chipIndicators: string[];
  clipBounds: [number, number];
  cv: {
    r2?: number | null;
    mae?: number | null;
    r2CiLow?: number | null;
    r2CiHigh?: number | null;
    h1Verdict?: "pass" | "inconclusive" | "fail" | null;
  };
  trainRows: number;
  model: JsStep;
  parityMaxDiff: number;
}

export interface BraketDevicePricing {
  id: string;
  name: string;
  provider: string;
  region: string;
  taskUsd: number;
  shotUsd: number;
  defaultShots: number;
}

export interface CostPreset {
  id: string;
  label: string;
  chip: string;
  shots: number;
  durationUs: number;
  twirling: number;
  dynamic: number;
  dynamicalDecoupling: number;
  depth: number;
  twoQubitGates: number;
  twoQubitDepth: number;
  size: number;
  numQubits: number;
  measures: number;
  observedSeconds: number | null;
}

export interface CostModelArtifact {
  schemaVersion: number;
  features: string[];
  shotsSeen: number[];
  secondsPerRu: number;
  ibmRule: {
    overheadSeconds: number;
    perExecutionSeconds: number;
  };
  physical: {
    overheadSeconds: number;
    twirlingOverheadSeconds: number;
    durationFillSeconds: number;
    perShotFallback: number;
    durationSlope: number;
    twirlingDurationSlope: number;
    twirlingPerShotSeconds: number;
    perShotByChip: Record<string, number>;
  };
  imputerMedians: number[];
  residual: JsStep;
  presets: CostPreset[];
  braket: {
    pricingUrl: string;
    taskUsd: number;
    devices: BraketDevicePricing[];
  };
  parityMaxDiff: number;
}

export interface IbmCostInputs {
  chip: string;
  shots: number;
  durationUs: number | null;
  twirling: number;
  dynamic: number;
  dynamicalDecoupling: number;
  depth: number;
  twoQubitGates: number;
  twoQubitDepth: number;
  size: number;
  numQubits: number;
  measures: number;
}

export interface IbmCostPrediction {
  predictedSeconds: number;
  physicalSeconds: number;
  residualSeconds: number;
  residualApplied: boolean;
  unseenChip: boolean;
  billedWholeSeconds: number;
  resourceUnits: number;
  ibmRuleSeconds: number;
  ibmRuleWholeSeconds: number;
  ibmRuleRus: number;
}

export interface BraketCostResult {
  perTaskUsd: number;
  taskFeeTotalUsd: number;
  shotFeeTotalUsd: number;
  totalUsd: number;
}

function evalSklearnTree(tree: JsSklearnTree, x: number[]): number {
  let node = 0;
  const { feature, threshold, left, right, value } = tree;
  while (feature[node] >= 0) {
    const v = Math.fround(x[feature[node]]);
    node = v <= threshold[node] ? left[node] : right[node];
  }
  return value[node];
}

function evalLgbmTree(tree: JsLgbmTree, x: number[]): number {
  let node = 0;
  const { feature, threshold, left, right, defaultLeft, value } = tree;
  while (feature[node] >= 0) {
    const v = x[feature[node]];
    if (Number.isNaN(v)) {
      node = defaultLeft[node] ? left[node] : right[node];
    } else {
      node = v <= threshold[node] ? left[node] : right[node];
    }
  }
  return value[node];
}

function evalXgbTree(tree: JsXgbTree, x: number[]): number {
  let node = 0;
  const { feature, threshold, yes, no, missing, value } = tree;
  while (feature[node] >= 0) {
    const v = x[feature[node]];
    if (Number.isNaN(v)) {
      node = missing[node];
    } else {
      const v32 = Math.fround(v);
      const t32 = Math.fround(threshold[node]);
      node = v32 < t32 ? yes[node] : no[node];
    }
  }
  return value[node];
}

export function evalModel(step: JsStep, rawInput: (number | null | undefined)[]): number {
  let x = rawInput.map((v) => (v == null || !Number.isFinite(v) ? Number.NaN : v));
  if (step.kind === "pipeline") {
    for (const sub of step.steps) {
      if (sub.kind === "imputer") {
        x = x.map((v, i) => (Number.isNaN(v) ? sub.medians[i] : v));
      } else if (sub.kind === "scaler") {
        x = x.map((v, i) => (sub.scale[i] !== 0 ? (v - sub.mean[i]) / sub.scale[i] : 0));
      } else {
        return evalModel(sub, x);
      }
    }
    throw new Error("Pipeline ended without an estimator");
  }
  if (step.kind === "ridge") {
    let sum = step.intercept;
    for (let i = 0; i < step.coef.length; i++) sum += step.coef[i] * x[i];
    return sum;
  }
  if (step.kind === "svr") {
    let sum = step.intercept;
    const { gamma, dualCoef, sv } = step;
    for (let k = 0; k < dualCoef.length; k++) {
      const row = sv[k];
      let dist2 = 0;
      for (let j = 0; j < row.length; j++) {
        const d = x[j] - row[j];
        dist2 += d * d;
      }
      sum += dualCoef[k] * Math.exp(-gamma * dist2);
    }
    return sum;
  }
  if (step.kind === "tree") {
    return evalSklearnTree(step, x);
  }
  if (step.kind === "rf") {
    let sum = 0;
    for (let i = 0; i < step.trees.length; i++) sum += evalSklearnTree(step.trees[i], x);
    return sum / step.trees.length;
  }
  if (step.kind === "gbr") {
    let sum = 0;
    for (let i = 0; i < step.trees.length; i++) sum += evalSklearnTree(step.trees[i], x);
    return step.init + step.lr * sum;
  }
  if (step.kind === "lgbm") {
    let sum = 0;
    for (let i = 0; i < step.trees.length; i++) sum += evalLgbmTree(step.trees[i], x);
    return sum;
  }
  if (step.kind === "xgb") {
    let sum = step.baseScore;
    for (let i = 0; i < step.trees.length; i++) sum += evalXgbTree(step.trees[i], x);
    return sum;
  }
  if (step.kind === "stacking") {
    const metaX = step.estimators.map((sub) => evalModel(sub, x));
    return evalModel(step.final, metaX);
  }
  throw new Error(`Unsupported model step: ${(step as { kind: string }).kind}`);
}

export function predictQuality(
  artifact: QualityModelArtifact,
  featureValues: Record<string, number | null | undefined>,
  targetChip = "",
): number {
  const vector = artifact.features.map((feat) => {
    if (feat.startsWith("chip.")) {
      return feat === `chip.${targetChip}` ? 1 : 0;
    }
    const v = featureValues[feat];
    return v == null || !Number.isFinite(v) ? Number.NaN : v;
  });
  const raw = evalModel(artifact.model, vector);
  const [lo, hi] = artifact.clipBounds;
  return Math.max(lo, Math.min(hi, raw));
}

export function predictIbmCost(model: CostModelArtifact, inputs: IbmCostInputs): IbmCostPrediction {
  const shots = Math.max(1, Math.round(inputs.shots));
  const durationS =
    inputs.durationUs != null && Number.isFinite(inputs.durationUs) && inputs.durationUs >= 0
      ? inputs.durationUs * 1e-6
      : model.physical.durationFillSeconds;
  const tw = inputs.twirling ? 1 : 0;
  const chipKnown = inputs.chip in model.physical.perShotByChip;
  const aChip = chipKnown ? model.physical.perShotByChip[inputs.chip] : model.physical.perShotFallback;
  const perShot =
    aChip +
    model.physical.durationSlope * durationS +
    model.physical.twirlingDurationSlope * durationS * tw +
    model.physical.twirlingPerShotSeconds * tw;
  const physicalSeconds =
    model.physical.overheadSeconds + model.physical.twirlingOverheadSeconds * tw + shots * perShot;

  const residualApplied = model.shotsSeen.includes(shots);
  let residualSeconds = 0;
  if (residualApplied) {
    const byName: Record<string, number | null> = {
      shots,
      duration_s: inputs.durationUs != null && Number.isFinite(inputs.durationUs) ? inputs.durationUs * 1e-6 : null,
      twirling: tw,
      dynamic: inputs.dynamic ? 1 : 0,
      dynamical_decoupling: inputs.dynamicalDecoupling ? 1 : 0,
      "b.depth": inputs.depth,
      "b.two_qubit_gates": inputs.twoQubitGates,
      "b.two_qubit_depth": inputs.twoQubitDepth,
      "b.size": inputs.size,
      "b.QiskitMetrics.basic_metrics.num_qubits": inputs.numQubits,
      "b.count_ops.measure": inputs.measures,
    };
    const rawVec = model.features.map((f, i) => {
      const v = byName[f];
      return v == null || !Number.isFinite(v) ? model.imputerMedians[i] : v;
    });
    residualSeconds = evalModel(model.residual, rawVec);
  }

  const predictedSeconds = Math.max(0, physicalSeconds + residualSeconds);
  const billedWholeSeconds = Math.max(1, Math.ceil(predictedSeconds));
  const resourceUnits = predictedSeconds / model.secondsPerRu;
  const ibmRuleSeconds = model.ibmRule.overheadSeconds + shots * model.ibmRule.perExecutionSeconds;
  return {
    predictedSeconds,
    physicalSeconds,
    residualSeconds,
    residualApplied,
    unseenChip: !chipKnown,
    billedWholeSeconds,
    resourceUnits,
    ibmRuleSeconds,
    ibmRuleWholeSeconds: Math.max(1, Math.ceil(ibmRuleSeconds)),
    ibmRuleRus: ibmRuleSeconds / model.secondsPerRu,
  };
}

export function calculateBraketCost(
  device: BraketDevicePricing,
  shots: number,
  tasks = 1,
): BraketCostResult {
  const safeShots = Math.max(0, Math.round(shots));
  const safeTasks = Math.max(1, Math.round(tasks));
  const perTaskUsd = device.taskUsd + safeShots * device.shotUsd;
  const taskFeeTotalUsd = safeTasks * device.taskUsd;
  const shotFeeTotalUsd = safeTasks * safeShots * device.shotUsd;
  return {
    perTaskUsd,
    taskFeeTotalUsd,
    shotFeeTotalUsd,
    totalUsd: taskFeeTotalUsd + shotFeeTotalUsd,
  };
}
