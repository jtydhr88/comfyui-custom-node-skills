# ComfyUI Frontend Scripts API Reference

Detailed reference for all importable modules from `src/scripts/`.

## Import Stability Levels

| Level | Modules | Behavior |
|---|---|---|
| **Stable** (no warning) | `scripts/app`, `scripts/api` | Guaranteed public API |
| **Internal** (console warning) | `scripts/widgets`, `scripts/domWidget`, `scripts/utils`, `scripts/pnginfo`, `scripts/changeTracker`, `scripts/defaultGraph`, `scripts/metadata/*` | Usable but may change without notice |
| **Deprecated** (removal planned) | `scripts/ui` | Will be removed; use Vue alternatives |

All imports use the Vite shim: `import { X } from "../../scripts/module.js"`.
Symbols are also accessible via `window.comfyAPI.<module>.<export>`.

---

## scripts/api — ComfyApi

```javascript
import { api, ComfyApi } from "../../scripts/api.js";
```

Only `api` and `ComfyApi` are exported (v1.60.1+); `UnauthorizedError` / `PromptExecutionError` can no longer be imported from here.

### ComfyApi Class (extends EventTarget)

**Properties:**
- `api_host` / `api_base` — server host and base path
- `initialClientId` / `clientId` — session identifiers
- `user` — current user ID
- `socket` — WebSocket instance
- `authToken` / `apiKey` — authentication credentials

**URL builders:**
- `internalURL(route)` — internal API URL
- `apiURL(route)` — public API URL
- `fileURL(route)` — file access URL

**Fetch:**
- `getRequestAuthHeaders({ method })` (v1.61+) — auth headers for your own requests; `getAuthStore()` is deprecated (warns once, `undefined` off-cloud)
- `fetchApi(route, options?)` — authenticated `fetch` wrapper (prefixes `/api`, adds auth headers). v1.55.2+: `options.timeoutMs` (default 60000 ms until response headers arrive, then aborts with `TimeoutError`; `null` disables it)

**Node definitions:**
- `getNodeDefs()` — fetch all node definitions from `/object_info`
- `getExtensions()` — list extension JS URLs

**Prompt execution:**
- `queuePrompt(number, data, options?)` — queue a prompt
- `interrupt(runningJobId)` — interrupt execution
- `cancelJob(jobId)` — cancel one job via `POST /api/jobs/{job_id}/cancel` (idempotent)
- `cancelJobs(jobIds)` — batch cancel via `POST /api/jobs/cancel` (best-effort)

**Queue / History:**
- `getQueue()` / `getHistory()` / `getJobDetail(jobId)`
- `getItems(type)` / `deleteItem(type, id)` / `clearItems(type)`

**Models:**
- `getModelFolders()` / `getModels(folder)`
- `viewMetadata(folder, model)`
- `getEmbeddings()`

**Settings (per-user, persisted on server):**
- `getSettings()` / `getSetting(id)` / `storeSettings(settings)` / `storeSetting(id, value)`

**User data (arbitrary file storage on server):**
- `getUserData(file)` / `storeUserData(file, data, options?)` / `deleteUserData(file)` — a non-200 `storeUserData` rejects with an `Error` carrying `.status` (v1.63+; 409 with `overwrite: false` is a "file exists" error) unless `throwOnError: false`
- `moveUserData(source, dest)` / `listUserDataFullInfo(dir)`

**System:**
- `getSystemStats()` — GPU/CPU stats
- `freeMemory(options)` — free execution cache
- `getLogs()` / `getRawLogs()` / `subscribeLogs(enabled)`
- `getFolderPaths()` — server folder paths

**Feature flags:**
- `serverSupportsFeature(name)` — boolean check
- `getServerFeature(name, defaultValue?)` — get feature value
- `getServerFeatures()` / `getClientFeatureFlags()`

**Workflow templates:**
- `getWorkflowTemplates()` / `getCoreWorkflowTemplates(locale?)`

**Subgraphs:**
- `getGlobalSubgraphData(id)` / `getGlobalSubgraphs()`

**i18n:**
- `getCustomNodesI18n()` — custom node translations

### Events

**Backend events (from WebSocket):**

| Event | Detail Fields |
|---|---|
| `status` | `exec_info` |
| `progress` | `value`, `max`, `node` |
| `executing` | node id string (`display_node` if set, else `node`) |
| `executed` | `node`, `display_node`, `output`, `prompt_id` |
| `execution_start` | `prompt_id`, `timestamp` |
| `execution_success` | `prompt_id`, `timestamp` |
| `execution_error` | `prompt_id`, `node_id`, `exception_message`, `exception_type`, `traceback` |
| `execution_interrupted` | `prompt_id` |
| `execution_warning` | `node`, `text`, `prompt_id` (v1.61+) |
| `execution_cached` | `nodes`, `prompt_id` |
| `b_preview` | binary preview blob — **deprecated v1.63** (listener warns once) |
| `b_preview_with_metadata` | `blob`, `nodeId`, `displayNodeId`, `realNodeId`, `parentNodeId`, `jobId`, `workflowId?` |
| `progress_text` | `nodeId`, `text`, `prompt_id?` (prompt id when the server sends it) |
| `progress_state` | progress state updates |
| `logs` | server log messages |
| `notification` | server notifications |
| `feature_flags` | feature flag updates |
| `asset_download` / `asset_export` | asset operations |

**Frontend events:**

| Event | When |
|---|---|
| `graphChanged` | Workflow graph modified |
| `autoQueueGraphChanged` | Prompt-relevant change while "Run (on change)" is active (ignores layout/title/viewport edits) |
| `promptQueueing` | Before prompt is queued |
| `promptQueued` | After prompt is queued |
| `graphCleared` | Graph cleared |
| `reconnecting` | WebSocket reconnecting |
| `reconnected` | WebSocket reconnected |

**Custom events:**
```javascript
api.addCustomEventListener("my_extension.event", callback);
api.removeCustomEventListener("my_extension.event", callback);
api.dispatchCustomEvent("my_extension.event", detailData);
```

---

## scripts/app — ComfyApp

```javascript
import { app, ComfyApp } from "../../scripts/app.js";
```

### `app` Singleton Properties

| Property | Type | Description |
|---|---|---|
| `api` | `ComfyApi` | API client singleton |
| `ui` | `ComfyUI` | Legacy UI instance |
| `extensionManager` | `ExtensionManager` | Extension lifecycle manager (sidebar, toast, dialog, commands, settings) |
| `graph` | `LGraph` | Root LiteGraph graph (deprecated, use `rootGraph`) |
| `rootGraph` | `LGraph` | Root LiteGraph graph (logs an error if read before init) |
| `rootGraphOrUndefined` | `LGraph \| undefined` | Same, without the error (v1.55.11+) |
| `isGraphReady` | boolean | Whether the root graph exists (safe, reactive) |
| `canvas` | `LGraphCanvas` | LiteGraph canvas instance (set during `setup`) |
| `canvasOrUndefined` | `LGraphCanvas \| undefined` | `undefined` before setup (v1.58+) |
| `canvasEl` | `HTMLCanvasElement` | Canvas DOM element |
| `nodeOutputs` | object | Execution output data per node ID; writes (`app.nodeOutputs[id] = out`, `delete`) sync to the output store (v1.53.2+) |
| `nodePreviewImages` | object | Preview images per node |
| `configuringGraph` | boolean | Whether graph is being configured |
| `vueAppReady` | boolean | Whether Vue app is mounted |
| `bodyTop/Left/Right/Bottom` | HTMLElement | Layout DOM elements |
| `canvasContainer` | HTMLElement | Canvas container element |
| `menu` | `ComfyAppMenu` | App menu instance |

**Deprecated `app` members** (still work): `graph` → `rootGraph`; `lastNodeErrors` / `lastExecutionError` → `app.extensionManager.*`; `runningNodeId`, `progress`, `shiftDown`, `widgets`, `extensions`, `storageLocation`, `isNewUserSession`, `resetView()`.

### `app` Methods

**Registration:**
- `registerExtension(extension)` — register a `ComfyExtension`
- `registerNodes()` / `registerNodeDef(nodeId, nodeDef)` / `registerNodesFromDefs(defs)`

**Graph operations:**
- `loadGraphData(graphData?, clean?, restore_view?, workflow?, options?)` — load workflow; resolves `false` (and runs `onGraphLoadError`) when called before the root graph exists (v1.63+)
- `graphToPrompt(graph?)` — serialize graph to API prompt format
- `queuePrompt(number, batchCount?, { queueNodeIds?, intent? })` — queue execution (v1.49+ options object; the old `queuePrompt(n, batch, queueNodeIds[])` form still works)
- `loadApiJson(apiData, fileName?, options?)` / `isApiJson(data)` — import API-format prompts (like `handleFile`, may resolve `false` when a load was skipped)
- `refreshComboInNodes()` / `reloadNodeDefs(defs?)` — refresh combo options / re-fetch node definitions; both resolve to a boolean (v1.61+)
- `refreshMissingModels({ silent?, reloadDefs? })` — re-run missing-model detection
- `clean()` — reset state
- `getNodeDefs()` — fetch node definitions

**File handling:**
- `handleFile(file, source)` / `handleFileList(fileList)`
- `handleAudioFileList(fileList)` / `handleVideoFileList(fileList)`

**Coordinate conversion:**
- `clientPosToCanvasPos(pos)` — screen → canvas coordinates
- `canvasPosToClientPos(pos)` — canvas → screen coordinates

**Context menus:**
- `collectCanvasMenuItems(canvas)` — gather canvas context menu items
- `collectNodeMenuItems(node)` — gather node context menu items

**Node layout:**
- `positionNodes(nodes)` / `positionBatchNodes(nodes, batchNode)`

**Clipboard (static):**
- `ComfyApp.clipspace` / `ComfyApp.clipspace_invalidate_handler`
- `ComfyApp.copyToClipspace(node)` / `ComfyApp.pasteFromClipspace(node)`
- `ComfyApp.open_maskeditor` / `ComfyApp.onClipspaceEditorSave()`

---

## scripts/widgets — Widget Constructors

```javascript
import { ComfyWidgets, addValueControlWidgets } from "../../scripts/widgets.js";
```

> **Warning**: Internal API, may change.

### ComfyWidgets Registry

Built-in widget constructors keyed by type string:

`INT`, `FLOAT`, `BOOLEAN`, `STRING`, `MARKDOWN`, `COMBO`, `IMAGEUPLOAD`, `COLOR`, `IMAGECOMPARE`, `BOUNDING_BOX`, `CHART`, `GALLERIA`, `PAINTER`, `COMPOSITOR`, `TEXTAREA`, `CURVE`, `RANGE`, `VIDEO_EDIT`, `VIDEO_CONCAT` (v1.61+), `RESOLUTION_PREVIEW`, `BOUNDING_BOXES`, `LIGHT_INFO_PREVIEW`, `COLORS`, `COMFY_DYNAMICCOMBO_V3`, `COMFY_DYNAMICGROUP_V3` (v1.57+) (plus widgets registered by extensions via `getCustomWidgets`). `isValidWidgetType(key)` checks this registry.

`GALLERIA` values are arrays of image URL strings; PrimeVue image objects (`itemImageSrc`) and Galleria options are no longer supported.

**Widget constructor signature:**
```typescript
type ComfyWidgetConstructor = (
  node: LGraphNode,
  inputName: string,
  inputData: InputSpec,
  app: ComfyApp,
  widgetName?: string
) => { widget: IBaseWidget; minWidth?: number; minHeight?: number }
```

### Control Widget Helpers

```javascript
import { addValueControlWidget, addValueControlWidgets } from "../../scripts/widgets.js";

// Add a fixed/increment/decrement/randomize control to a seed widget
const control = addValueControlWidget(node, seedWidget, "randomize");

// Lower-level form: returns [controlWidget, ...filterWidgets]
addValueControlWidgets(node, seedWidget, "fixed", {
    addFilterList: false,               // combo targets add a filter text widget unless false
    controlAfterGenerateName: "my_control",
});

// Find the control of a core INT/FLOAT/COMBO widget (core sets linkedWidgets)
const ctrl = seedWidget.linkedWidgets?.[0]
    ?? node.widgets?.find((w) => w.name === "control_after_generate");
```

`IS_CONTROL_WIDGET` is no longer exported from `scripts/widgets.js` (v1.58+); the value-control code moved to `src/core/graph/widgets/` but the helpers above are still re-exported. The control's label follows the `Comfy.WidgetControlMode` setting ("before"/"after"), and `updateControlWidgetLabel(widget)` refreshes it.

---

## scripts/domWidget — DOM-Based Widgets

```javascript
import { addWidget, DOMWidgetImpl } from "../../scripts/domWidget.js";
```

> **Warning**: Internal API, may change.

### node.addDOMWidget()

```javascript
node.addDOMWidget(name, type, element, options);
```

**DOMWidgetOptions:**
- `serialize` — boolean, include in API workflow
- `getValue()` / `setValue(v)` — custom get/set
- `onHide()` — called when widget hidden
- `hideOnZoom` — hide when zoomed out
- `selectOn` — event array for selection (e.g., `["focus", "click"]`)
- `getMinHeight()` / `getMaxHeight()` / `getHeight()` — sizing (`getHeight` may return a number or `"50%"`)
- `onDraw(widget)` — called each canvas draw; `margin` — px around the element
- `afterResize()` — resize hook (`beforeResize` is deprecated and actually fires after resize)
- Plus generic widget options such as `hidden`, `surfaces`, `hideInPanel`

A DOM widget whose name duplicates an existing widget on the node may be refused (v1.58+) — keep names unique.

### ComponentWidgetImpl

For wrapping Vue components as widgets (the component receives `modelValue`, `widget` and `onUpdate:modelValue` props automatically). The constructor takes a single options object:

```javascript
import { ComponentWidgetImpl, addWidget } from "../../scripts/domWidget.js";

let state = {};
const widget = new ComponentWidgetImpl({
  node,
  name: "my_state",
  component: MyVueComponent,                     // bundled with your extension
  inputSpec: { name: "my_state", type: "MY_STATE" },
  props: { accent: "red" },                      // optional extra props
  options: { getValue: () => state, setValue: (v) => { state = v; } },
});
addWidget(node, widget);
```

---

## scripts/utils — Utility Functions

```javascript
import { addStylesheet, uploadFile, clone } from "../../scripts/utils.js";
```

> **Warning**: Internal API, may change.

| Function | Description |
|---|---|
| `clone(obj)` | Deep clone via `structuredClone` with JSON fallback |
| `addStylesheet(urlOrFile, relativeTo?)` | Add a `<link>` stylesheet; pass `import.meta.url` to load the sibling `.css` of your `.js` |
| `uploadFile(accept)` | Open a file picker (`accept` like `"image/*"`); resolves to the selected `File` |
| `applyTextReplacements(app, value)` | Expand `%date:…%` / `%Node.widget%` placeholders |
| `prop(obj, name, defaultVal, setter?)` | Define reactive getter/setter property |
| `getStorageValue(id)` | Read from sessionStorage or localStorage |
| `setStorageValue(id, value)` | Write to both sessionStorage and localStorage |

`downloadBlob` is only a re-export in this module, so it is not available through the `scripts/utils.js` shim.

---

## scripts/pnginfo — Metadata Extraction

```javascript
import { getPngMetadata, getWebpMetadata, importA1111 } from "../../scripts/pnginfo.js";
```

> **Warning**: Internal API, may change.

| Function | Description |
|---|---|
| `getPngMetadata(file)` | Extract workflow/prompt metadata from PNG |
| `getWebpMetadata(file)` | Extract metadata from WebP (EXIF parsing) |
| `getFlacMetadata(file)` | Extract metadata from FLAC audio |
| `getAvifMetadata(file)` | Extract metadata from AVIF image |
| `getLatentMetadata(file)` | Extract metadata from safetensors |
| `importA1111(graph, parameters)` | Import A1111-format prompt into graph |

---

## scripts/ui — Legacy UI (Deprecated)

```javascript
import { $el, ComfyDialog } from "../../scripts/ui.js";
```

> **Deprecated**: Removal planned (still present as of v1.58). Use Vue alternatives. `$el` is also exported from `scripts/ui/utils.js`.

| Export | Description |
|---|---|
| `$el(tag, props?, children?)` | DOM element creation helper |
| `ComfyDialog` | Modal dialog class with `show(html)` / `close()` |
| `ComfyUI` | Legacy menu class |

---

## scripts/changeTracker — Undo/Redo

```javascript
import { ChangeTracker } from "../../scripts/changeTracker.js";
```

> **Warning**: Internal API, may change.

| Member | Description |
|---|---|
| `activeState` | Current graph state |
| `undoQueue` / `redoQueue` | State queues |
| `undo()` / `redo()` | Undo/redo operations |
| `beforeChange()` / `afterChange()` | Bracket a change |
| `static init(app)` | Initialize tracking |

---

## scripts/metadata/ — File Format Parsers

Low-level metadata extraction for various file formats:

| Module | Exports |
|---|---|
| `metadata/png` | `getFromPngBuffer`, `getFromPngFile` |
| `metadata/flac` | `getFromFlacBuffer`, `getFromFlacFile` |
| `metadata/avif` | `getFromAvifFile` |
| `metadata/svg` | `getSvgMetadata` |
| `metadata/ebml` | `getFromWebmFile` |
| `metadata/isobmff` | `getFromIsobmffFile` |
| `metadata/json` | `getDataFromJSON` |
| `metadata/parser` | `getWorkflowDataFromFile` |
| `metadata/gltf` | `getGltfBinaryMetadata` |
| `metadata/ogg` | `getOggMetadata` |
| `metadata/mp3` | `getMp3Metadata` |

---

## scripts/ui/ — Legacy UI Components

| Module | Exports |
|---|---|
| `ui/dialog` | `ComfyDialog` |
| `ui/settings` | `ComfySettingsDialog` (deprecated, use settingStore) |
| `ui/imagePreview` | `calculateImageGrid`, `createImageHost` |
| `ui/draggableList` | `DraggableList` |
| `ui/toggleSwitch` | `toggleSwitch` |
| `ui/utils` | `applyClasses`, `toggleElement` |
| `ui/components/button` | `ComfyButton` |
| `ui/components/buttonGroup` | `ComfyButtonGroup` |
| `ui/components/splitButton` | `ComfySplitButton` |
| `ui/components/popup` | `ComfyPopup` |
| `ui/components/asyncDialog` | `ComfyAsyncDialog` |
| `ui/menu/index` | `ComfyAppMenu` (re-exports above components) |

---

## scripts/defaultGraph

```javascript
import { defaultGraph, blankGraph } from "../../scripts/defaultGraph.js";
```

| Export | Description |
|---|---|
| `defaultGraph` | Default workflow JSON object |
| `defaultGraphJSON` | Stringified default workflow |
| `blankGraph` | Empty workflow JSON |
