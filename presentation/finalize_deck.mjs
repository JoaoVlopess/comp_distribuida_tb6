import path from "node:path";
import { pathToFileURL } from "node:url";

const workspaceDir = process.cwd();
const runtime = process.env.PRESENTATIONS_SKILL;
const python = process.env.PRESENTATIONS_PYTHON;
if (!runtime || !python) throw new Error("Defina PRESENTATIONS_SKILL e PRESENTATIONS_PYTHON.");
const validators = path.join(runtime, "container_tools");
const { finalizePresentation } = await import(pathToFileURL(
  path.join(validators, "artifact_tool_utils.mjs"),
).href);
const candidatePath = path.resolve(process.argv[2]);
const finalPath = path.resolve(process.argv[3]);
const tableOwners = [3, 9, 11];
const chartOwners = [13, 14, 15, 16, 17, 18];
const validation = await finalizePresentation({
  workspaceDir, candidatePath, finalPath,
  explicitTotalSlideCount: 21,
  requiredNativeTableOwnerSlides: tableOwners,
  requiredNativeChartOwnerSlides: chartOwners,
  nativeChartTargetApplication: "portable",
  materializeLiteralChartWorkbooks: true,
  fontPolicy: { basis: "design", families: ["Aptos", "Consolas"] },
  pythonExecutable: python,
  integrityValidatorPath: path.join(validators, "inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(validators, "inspect_presentation_layout_geometry.py"),
  layoutArgs: [
    "--expected-slide-size-emu", "12192000,6858000",
    "--validate-heading-fit",
    ...tableOwners.flatMap(number => ["--require-native-table-slide", String(number)]),
  ],
  verifyArtifactToolImport: true,
  receiptPath: path.join(path.dirname(candidatePath), path.basename(finalPath) + ".validation.json"),
});
console.log(JSON.stringify(validation));
