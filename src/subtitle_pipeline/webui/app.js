const apiKeyInput = document.getElementById("apiKey");
const processingModeSelect = document.getElementById("processingMode");
const actionModeHint = document.getElementById("actionModeHint");
const settingsScopeHint = document.getElementById("settingsScopeHint");

const batchSection = document.getElementById("batchSection");
const inputDirInput = document.getElementById("inputDir");
const manifestPathInput = document.getElementById("manifestPath");
const outputRootInput = document.getElementById("outputRoot");
const processedOutputSubfolderInput = document.getElementById("processedOutputSubfolder");
const skippedOutputSubfolderInput = document.getElementById("skippedOutputSubfolder");
const recursiveScanCheckbox = document.getElementById("recursiveScan");
const autoSkipMusicOnlyCheckbox = document.getElementById("autoSkipMusicOnly");
const musicSkipCopyRootInput = document.getElementById("musicSkipCopyRoot");
const musicSkipRelativeToInput = document.getElementById("musicSkipRelativeTo");
const musicSkipSubfolderNameInput = document.getElementById("musicSkipSubfolderName");
const scanBatchBtn = document.getElementById("scanBatchBtn");
const applySelectedToCheckedBtn = document.getElementById("applySelectedToCheckedBtn");
const batchPreview = document.getElementById("batchPreview");
const batchInspectInfo = document.getElementById("batchInspectInfo");
const batchOutputPreview = document.getElementById("batchOutputPreview");
const batchVideoList = document.getElementById("batchVideoList");
const batchQuickSettingsCard = document.getElementById("batchQuickSettingsCard");
const batchQuickScopeHint = document.getElementById("batchQuickScopeHint");
const batchQuickPresetSelect = document.getElementById("batchQuickPreset");
const batchQuickRenderDubbedCheckbox = document.getElementById("batchQuickRenderDubbed");
const batchQuickTtsGainInput = document.getElementById("batchQuickTtsGain");
const batchQuickTtsProviderSelect = document.getElementById("batchQuickTtsProvider");
const batchQuickTtsVoiceSelect = document.getElementById("batchQuickTtsVoice");
const batchQuickTtsProfileSelect = document.getElementById("batchQuickTtsProfile");
const batchQuickQaModeSelect = document.getElementById("batchQuickQaMode");
const batchQuickQuestionVoiceSelect = document.getElementById("batchQuickQuestionVoice");
const batchQuickAnswerVoiceSelect = document.getElementById("batchQuickAnswerVoice");

const singleSection = document.getElementById("singleSection");
const singleVideoFileInput = document.getElementById("singleVideoFile");
const uploadedVideoPathInput = document.getElementById("uploadedVideoPath");
const singleManifestPathInput = document.getElementById("singleManifestPath");
const singleOutputRootInput = document.getElementById("singleOutputRoot");
const uploadSingleBtn = document.getElementById("uploadSingleBtn");
const inspectSingleBtn = document.getElementById("inspectSingleBtn");
const singlePreview = document.getElementById("singlePreview");
const singleInspectInfo = document.getElementById("singleInspectInfo");
const singleOutputPreview = document.getElementById("singleOutputPreview");

const subtitleModeSelect = document.getElementById("subtitleMode");
const translateEnabledCheckbox = document.getElementById("translateEnabled");
const translateModeSelect = document.getElementById("translateMode");
const translateBatchSizeInput = document.getElementById("translateBatchSize");
const stopAfterStageSelect = document.getElementById("stopAfterStage");
const processingPresetSelect = document.getElementById("processingPreset");
const sourceLangSelect = document.getElementById("sourceLang");
const targetLangSelect = document.getElementById("targetLang");
const maskModeSelect = document.getElementById("maskMode");
const maskBottomRatioInput = document.getElementById("maskBottomRatio");
const overlaySubtitlesCheckbox = document.getElementById("overlaySubtitles");
const overwriteCheckbox = document.getElementById("overwrite");

const ttsVoiceSelect = document.getElementById("ttsVoice");
const ttsProfileSelect = document.getElementById("ttsProfile");
const ttsTimingSelect = document.getElementById("ttsTimingMode");
const ttsGainInput = document.getElementById("ttsGain");
const ttsProviderSelect = document.getElementById("ttsProvider");
const audioMixSelect = document.getElementById("audioMixMode");
const originalAudioVolumeInput = document.getElementById("originalAudioVolume");
const enableAudioSeparationCheckbox = document.getElementById("enableAudioSeparation");
const keepSeparatedBgmForMixCheckbox = document.getElementById("keepSeparatedBgmForMix");
const useSeparatedVocalAsReferenceCheckbox = document.getElementById("useSeparatedVocalAsReference");
const separatedBgmVolumeInput = document.getElementById("separatedBgmVolume");
const renderDubbedCheckbox = document.getElementById("renderDubbed");
const renderHardCheckbox = document.getElementById("renderHard");
const renderSoftCheckbox = document.getElementById("renderSoft");
const dubbingModeHint = document.getElementById("dubbingModeHint");
const gptSovitsConfigCard = document.getElementById("gptSovitsConfigCard");
const gptSovitsApiUrlInput = document.getElementById("gptSovitsApiUrl");
const gptSovitsVoicePresetSelect = document.getElementById("gptSovitsVoicePreset");
const gptSovitsRefAudioPathInput = document.getElementById("gptSovitsRefAudioPath");
const gptSovitsPromptTextInput = document.getElementById("gptSovitsPromptText");
const gptSovitsPromptLangSelect = document.getElementById("gptSovitsPromptLang");
const gptSovitsTextLangSelect = document.getElementById("gptSovitsTextLang");
const gptSovitsSpeedFactorInput = document.getElementById("gptSovitsSpeedFactor");
const gptSovitsTextSplitMethodSelect = document.getElementById("gptSovitsTextSplitMethod");
const qaQuestionVoicePresetSelect = document.getElementById("qaQuestionVoicePreset");
const qaAnswerVoicePresetSelect = document.getElementById("qaAnswerVoicePreset");
const refreshLocalVoicesBtn = document.getElementById("refreshLocalVoicesBtn");
const saveDefaultLocalVoiceBtn = document.getElementById("saveDefaultLocalVoiceBtn");
const saveQuestionLocalVoiceBtn = document.getElementById("saveQuestionLocalVoiceBtn");
const saveAnswerLocalVoiceBtn = document.getElementById("saveAnswerLocalVoiceBtn");
const localVoiceLibraryHint = document.getElementById("localVoiceLibraryHint");
const qaDualVoiceModeSelect = document.getElementById("qaDualVoiceMode");
const qaQuestionVoiceSelect = document.getElementById("qaQuestionVoice");
const qaQuestionProfileSelect = document.getElementById("qaQuestionProfile");
const qaAnswerVoiceSelect = document.getElementById("qaAnswerVoice");
const qaAnswerProfileSelect = document.getElementById("qaAnswerProfile");
const qaQuestionRefAudioPathInput = document.getElementById("qaQuestionRefAudioPath");
const qaQuestionPromptTextInput = document.getElementById("qaQuestionPromptText");
const qaAnswerRefAudioPathInput = document.getElementById("qaAnswerRefAudioPath");
const qaAnswerPromptTextInput = document.getElementById("qaAnswerPromptText");
const qaOverlapStrategySelect = document.getElementById("qaOverlapStrategy");
const externalVoicePlatformSelect = document.getElementById("externalVoicePlatform");
const externalVoiceNameInput = document.getElementById("externalVoiceName");
const externalVoiceIdInput = document.getElementById("externalVoiceId");
const externalVoiceNoteInput = document.getElementById("externalVoiceNote");

const ffmpegStatus = document.getElementById("ffmpeg-status");
const ffprobeStatus = document.getElementById("ffprobe-status");
const apiStatus = document.getElementById("api-status");
const runStatus = document.getElementById("run-status");
const resultBanner = document.getElementById("resultBanner");
const generateCurrentVoiceSampleBtn = document.getElementById("generateCurrentVoiceSampleBtn");
const generateAllVoiceSamplesBtn = document.getElementById("generateAllVoiceSamplesBtn");
const refreshVoiceSamplesBtn = document.getElementById("refreshVoiceSamplesBtn");
const voiceSampleCard = document.getElementById("voiceSampleCard");
const voiceSamplePlayer = document.getElementById("voiceSamplePlayer");
const voiceSampleTitle = document.getElementById("voiceSampleTitle");
const voiceSampleInfo = document.getElementById("voiceSampleInfo");
const voiceSampleList = document.getElementById("voiceSampleList");

const previewDefaultVoiceBtn = document.getElementById("previewDefaultVoiceBtn");
const previewQuestionVoiceBtn = document.getElementById("previewQuestionVoiceBtn");
const previewAnswerVoiceBtn = document.getElementById("previewAnswerVoiceBtn");
const localVoicePreviewBar = document.getElementById("localVoicePreviewBar");
const localVoicePreviewLabel = document.getElementById("localVoicePreviewLabel");
const localVoicePreviewPlayer = document.getElementById("localVoicePreviewPlayer");
const stopLocalVoicePreviewBtn = document.getElementById("stopLocalVoicePreviewBtn");
const batchQuickVoicePreviewBar = document.getElementById("batchQuickVoicePreviewBar");
const batchQuickPreviewPlayBtn = document.getElementById("batchQuickPreviewPlayBtn");
const batchQuickPreviewLabel = document.getElementById("batchQuickPreviewLabel");
const batchQuickPreviewPlayer = document.getElementById("batchQuickPreviewPlayer");
const batchQuickPreviewStopBtn = document.getElementById("batchQuickPreviewStopBtn");
const resultPreview = document.getElementById("resultPreview");
const resultPreviewTitle = document.getElementById("resultPreviewTitle");
const resultPreviewInfo = document.getElementById("resultPreviewInfo");
const resultPreviewActions = document.getElementById("resultPreviewActions");
const logOutput = document.getElementById("logOutput");
const jobBoard = document.getElementById("jobBoard");

const generateManifestBtn = document.getElementById("generateManifestBtn");
const runManifestBtn = document.getElementById("runManifestBtn");
const stopRunBtn = document.getElementById("stopRunBtn");
const rerunFailedBtn = document.getElementById("rerunFailedBtn");
const refreshStatusBtn = document.getElementById("refreshStatusBtn");

let singlePreviewUrl = "";
let batchVideos = [];
let activeBatchVideoId = "";

// ---------- Batch session persistence (localStorage) ----------
const BATCH_STORAGE_KEY = "vsp_batch_session";

function saveBatchSession() {
  if (!batchVideos.length) {
    localStorage.removeItem(BATCH_STORAGE_KEY);
    return;
  }
  try {
    const session = {
      ts: Date.now(),
      inputDir: inputDirInput.value.trim(),
      manifestPath: manifestPathInput.value.trim(),
      outputRoot: outputRootInput.value.trim(),
      processedSubfolder: processedOutputSubfolderInput.value.trim(),
      skippedSubfolder: skippedOutputSubfolderInput.value.trim(),
      recursiveScan: recursiveScanCheckbox.checked,
      activeBatchVideoId,
      videos: batchVideos.map((v) => ({
        id: v.id,
        file_name: v.file_name,
        video_path: v.video_path,
        relative_path: v.relative_path || "",
        duration_seconds: v.duration_seconds,
        has_audio: v.has_audio,
        subtitle_stream_count: v.subtitle_stream_count,
        selected: v.selected,
        overrides: v.overrides,
      })),
    };
    localStorage.setItem(BATCH_STORAGE_KEY, JSON.stringify(session));
  } catch {
    // Ignore quota exceeded or serialization errors.
  }
}

function loadBatchSession() {
  try {
    const raw = localStorage.getItem(BATCH_STORAGE_KEY);
    if (!raw) return false;
    const session = JSON.parse(raw);
    if (!session || !Array.isArray(session.videos) || !session.videos.length) return false;

    // Restore input fields.
    if (session.inputDir) inputDirInput.value = session.inputDir;
    if (session.manifestPath) manifestPathInput.value = session.manifestPath;
    if (session.outputRoot) outputRootInput.value = session.outputRoot;
    if (session.processedSubfolder) processedOutputSubfolderInput.value = session.processedSubfolder;
    if (session.skippedSubfolder) skippedOutputSubfolderInput.value = session.skippedSubfolder;
    if (typeof session.recursiveScan === "boolean") recursiveScanCheckbox.checked = session.recursiveScan;

    // Restore video list.
    batchVideos = session.videos.map((v) => ({
      ...v,
      overrides: v.overrides || {},
    }));
    activeBatchVideoId = session.activeBatchVideoId || (batchVideos.length ? batchVideos[0].id : "");

    // Restore active video's form.
    if (activeBatchVideoId) {
      loadBatchVideoIntoForm(activeBatchVideoId);
    }
    renderBatchVideoList();
    updateBatchPreview();
    updateSettingsScopeHint();
    updateBatchQuickSettingsState();

    const ageMinutes = Math.round((Date.now() - (session.ts || 0)) / 60000);
    setBanner(`已恢复上次的批量会话（${batchVideos.length} 个视频，${ageMinutes} 分钟前保存）。`, "success");
    return true;
  } catch {
    return false;
  }
}

function clearBatchSession() {
  localStorage.removeItem(BATCH_STORAGE_KEY);
}
let lastSingleInspection = null;
let resultPreviewJobId = "";
let resultPreviewArtifactKey = "";
let latestJobs = [];
let voiceSamples = [];
let activeVoiceSample = "";
let localVoiceProfiles = [];
let syncingBatchQuickControls = false;
const OPENAI_TTS_VOICE_OPTIONS_HTML = ttsVoiceSelect.innerHTML;
const OPENAI_QA_QUESTION_VOICE_OPTIONS_HTML = qaQuestionVoiceSelect.innerHTML;
const OPENAI_QA_ANSWER_VOICE_OPTIONS_HTML = qaAnswerVoiceSelect.innerHTML;
const DEFAULT_OPENAI_VOICE_SELECTIONS = {
  default: ttsVoiceSelect.value || "shimmer",
  question: qaQuestionVoiceSelect.value || "shimmer",
  answer: qaAnswerVoiceSelect.value || "cedar",
};
let cachedOpenAiVoiceSelections = { ...DEFAULT_OPENAI_VOICE_SELECTIONS };
const PROJECT_ROOT_WINDOWS = "F:\\Codex_Project\\Video_Subtitle_Pipeline";
const LEGACY_PROJECT_ROOT_WINDOWS = "F:\\ffmpeg";

document.getElementById("saveApiKeyBtn").addEventListener("click", saveApiKey);
generateManifestBtn.addEventListener("click", generateCurrentManifest);
runManifestBtn.addEventListener("click", runCurrentManifest);
stopRunBtn.addEventListener("click", stopRun);
rerunFailedBtn.addEventListener("click", rerunFailedJobs);
refreshStatusBtn.addEventListener("click", refreshStatus);
processingModeSelect.addEventListener("change", updateModeUI);
inputDirInput.addEventListener("input", syncBatchManifestPath);
inputDirInput.addEventListener("change", syncBatchManifestPath);
inputDirInput.addEventListener("blur", syncBatchManifestPath);
outputRootInput.addEventListener("input", updateBatchOutputPreview);
outputRootInput.addEventListener("change", updateBatchOutputPreview);
processedOutputSubfolderInput.addEventListener("input", updateBatchOutputPreview);
processedOutputSubfolderInput.addEventListener("change", updateBatchOutputPreview);
skippedOutputSubfolderInput.addEventListener("input", updateBatchOutputPreview);
skippedOutputSubfolderInput.addEventListener("change", updateBatchOutputPreview);
scanBatchBtn.addEventListener("click", scanBatchVideos);
applySelectedToCheckedBtn.addEventListener("click", applyCurrentSettingsToCheckedVideos);
singleVideoFileInput.addEventListener("change", handleSingleVideoSelection);
singleOutputRootInput.addEventListener("input", updateSingleOutputPreview);
singleOutputRootInput.addEventListener("change", updateSingleOutputPreview);
singleManifestPathInput.addEventListener("input", updateSingleOutputPreview);
singleManifestPathInput.addEventListener("change", updateSingleOutputPreview);
uploadSingleBtn.addEventListener("click", uploadSingleVideo);
inspectSingleBtn.addEventListener("click", inspectSingleVideo);
translateModeSelect.addEventListener("change", updateTranslateModeUI);
translateEnabledCheckbox.addEventListener("change", onSettingsChanged);
processingPresetSelect.addEventListener("change", applySelectedPreset);
renderDubbedCheckbox.addEventListener("change", onSettingsChanged);
ttsProviderSelect.addEventListener("change", onSettingsChanged);
gptSovitsVoicePresetSelect.addEventListener("change", () => applyLocalVoicePreset("default"));
qaQuestionVoicePresetSelect.addEventListener("change", () => applyLocalVoicePreset("question"));
qaAnswerVoicePresetSelect.addEventListener("change", () => applyLocalVoicePreset("answer"));
refreshLocalVoicesBtn.addEventListener("click", loadLocalVoiceProfiles);
saveDefaultLocalVoiceBtn.addEventListener("click", () => saveLocalVoiceProfile("default"));
saveQuestionLocalVoiceBtn.addEventListener("click", () => saveLocalVoiceProfile("question"));
saveAnswerLocalVoiceBtn.addEventListener("click", () => saveLocalVoiceProfile("answer"));
generateCurrentVoiceSampleBtn.addEventListener("click", () => generateVoiceSamples("current"));
generateAllVoiceSamplesBtn.addEventListener("click", () => generateVoiceSamples("all"));
refreshVoiceSamplesBtn.addEventListener("click", loadVoiceSamples);
previewDefaultVoiceBtn.addEventListener("click", () => playLocalVoicePreview("default"));
previewQuestionVoiceBtn.addEventListener("click", () => playLocalVoicePreview("question"));
previewAnswerVoiceBtn.addEventListener("click", () => playLocalVoicePreview("answer"));
stopLocalVoicePreviewBtn.addEventListener("click", stopLocalVoicePreview);
batchQuickPreviewPlayBtn.addEventListener("click", playBatchQuickVoicePreview);
batchQuickPreviewStopBtn.addEventListener("click", stopBatchQuickVoicePreview);
ttsVoiceSelect.addEventListener("change", () => {
  if (ttsProviderSelect.value === "gptsovits_local_api") {
    applyTopVoiceSelectionToLocalProvider("default");
    return;
  }
  cacheCurrentOpenAiVoiceSelections();
  onSettingsChanged();
  updateVoiceSampleSelectionHint();
});
qaQuestionVoiceSelect.addEventListener("change", () => {
  if (ttsProviderSelect.value === "gptsovits_local_api") {
    applyTopVoiceSelectionToLocalProvider("question");
    return;
  }
  cacheCurrentOpenAiVoiceSelections();
});
qaAnswerVoiceSelect.addEventListener("change", () => {
  if (ttsProviderSelect.value === "gptsovits_local_api") {
    applyTopVoiceSelectionToLocalProvider("answer");
    return;
  }
  cacheCurrentOpenAiVoiceSelections();
});

for (const element of getSettingsElements()) {
  if (element === translateEnabledCheckbox || element === processingPresetSelect || element === renderDubbedCheckbox) {
    continue;
  }
  element.addEventListener("change", onSettingsChanged);
}

refreshStatus();
setInterval(refreshStatus, 2500);
migrateLegacyProjectPaths();
syncBatchManifestPath();
updateTranslateModeUI();
applySelectedPreset();
setupBatchQuickControls();
updateModeUI();
updateBatchOutputPreview();
updateSingleOutputPreview();
loadVoiceSamples();
loadLocalVoiceProfiles();

// Restore previous batch session if available.
if (!isSingleMode()) {
  loadBatchSession();
}

function setupBatchQuickControls() {
  cloneSelectOptions(processingPresetSelect, batchQuickPresetSelect);
  cloneSelectOptions(ttsProviderSelect, batchQuickTtsProviderSelect);
  cloneSelectOptions(ttsVoiceSelect, batchQuickTtsVoiceSelect);
  cloneSelectOptions(ttsProfileSelect, batchQuickTtsProfileSelect);
  cloneSelectOptions(qaDualVoiceModeSelect, batchQuickQaModeSelect);
  cloneSelectOptions(qaQuestionVoiceSelect, batchQuickQuestionVoiceSelect);
  cloneSelectOptions(qaAnswerVoiceSelect, batchQuickAnswerVoiceSelect);

  batchQuickPresetSelect.addEventListener("change", () => {
    if (syncingBatchQuickControls) {
      return;
    }
    processingPresetSelect.value = batchQuickPresetSelect.value || "custom_manual";
    applySelectedPreset();
  });
  batchQuickRenderDubbedCheckbox.addEventListener("change", () => {
    if (syncingBatchQuickControls) {
      return;
    }
    renderDubbedCheckbox.checked = batchQuickRenderDubbedCheckbox.checked;
    onSettingsChanged();
  });
  batchQuickTtsGainInput.addEventListener("change", () => {
    if (syncingBatchQuickControls) {
      return;
    }
    ttsGainInput.value = batchQuickTtsGainInput.value;
    onSettingsChanged();
  });
  batchQuickTtsProviderSelect.addEventListener("change", () => {
    if (syncingBatchQuickControls) {
      return;
    }
    ttsProviderSelect.value = batchQuickTtsProviderSelect.value;
    onSettingsChanged();
    updateBatchQuickVoicePreviewState();
  });
  batchQuickTtsVoiceSelect.addEventListener("change", () => {
    if (syncingBatchQuickControls) {
      return;
    }
    ttsVoiceSelect.value = batchQuickTtsVoiceSelect.value;
    if (ttsProviderSelect.value === "gptsovits_local_api") {
      applyTopVoiceSelectionToLocalProvider("default");
      updateBatchQuickVoicePreviewState();
      return;
    }
    cacheCurrentOpenAiVoiceSelections();
    onSettingsChanged();
    updateBatchQuickVoicePreviewState();
  });
  batchQuickTtsProfileSelect.addEventListener("change", () => {
    if (syncingBatchQuickControls) {
      return;
    }
    ttsProfileSelect.value = batchQuickTtsProfileSelect.value;
    onSettingsChanged();
  });
  batchQuickQaModeSelect.addEventListener("change", () => {
    if (syncingBatchQuickControls) {
      return;
    }
    qaDualVoiceModeSelect.value = batchQuickQaModeSelect.value;
    onSettingsChanged();
  });
  batchQuickQuestionVoiceSelect.addEventListener("change", () => {
    if (syncingBatchQuickControls) {
      return;
    }
    qaQuestionVoiceSelect.value = batchQuickQuestionVoiceSelect.value;
    if (ttsProviderSelect.value === "gptsovits_local_api") {
      applyTopVoiceSelectionToLocalProvider("question");
      return;
    }
    cacheCurrentOpenAiVoiceSelections();
    onSettingsChanged();
  });
  batchQuickAnswerVoiceSelect.addEventListener("change", () => {
    if (syncingBatchQuickControls) {
      return;
    }
    qaAnswerVoiceSelect.value = batchQuickAnswerVoiceSelect.value;
    if (ttsProviderSelect.value === "gptsovits_local_api") {
      applyTopVoiceSelectionToLocalProvider("answer");
      return;
    }
    cacheCurrentOpenAiVoiceSelections();
    onSettingsChanged();
  });

  updateBatchQuickSettingsState();
}

function cloneSelectOptions(sourceSelect, targetSelect) {
  if (!sourceSelect || !targetSelect) {
    return;
  }
  targetSelect.innerHTML = sourceSelect.innerHTML;
}

function getBatchQuickControls() {
  return [
    batchQuickPresetSelect,
    batchQuickRenderDubbedCheckbox,
    batchQuickTtsGainInput,
    batchQuickTtsProviderSelect,
    batchQuickTtsVoiceSelect,
    batchQuickTtsProfileSelect,
    batchQuickQaModeSelect,
    batchQuickQuestionVoiceSelect,
    batchQuickAnswerVoiceSelect,
  ];
}

function syncBatchQuickControlsFromMainForm() {
  syncingBatchQuickControls = true;
  batchQuickPresetSelect.value = processingPresetSelect.value || "custom_manual";
  batchQuickRenderDubbedCheckbox.checked = renderDubbedCheckbox.checked;
  batchQuickTtsGainInput.value = normalizeBoundedFloat(ttsGainInput.value, 2.5, 0.5, 3.0).toFixed(2);
  batchQuickTtsProviderSelect.value = ttsProviderSelect.value || "openai_speech";
  batchQuickTtsVoiceSelect.value = ttsVoiceSelect.value || "cedar";
  batchQuickTtsProfileSelect.value = ttsProfileSelect.value || "cinematic_baritone";
  batchQuickQaModeSelect.value = qaDualVoiceModeSelect.value || "auto";
  batchQuickQuestionVoiceSelect.value = qaQuestionVoiceSelect.value || "shimmer";
  batchQuickAnswerVoiceSelect.value = qaAnswerVoiceSelect.value || "cedar";
  syncingBatchQuickControls = false;
}

function updateBatchQuickSettingsState() {
  if (!batchQuickSettingsCard) {
    return;
  }
  const inBatchMode = !isSingleMode();
  batchQuickSettingsCard.style.display = inBatchMode ? "" : "none";
  if (!inBatchMode) {
    return;
  }

  const activeVideo = batchVideos.find((item) => item.id === activeBatchVideoId);
  const disabled = !activeVideo;
  for (const control of getBatchQuickControls()) {
    control.disabled = disabled;
  }
  if (!activeVideo) {
    batchQuickScopeHint.textContent = "先扫描并点选一个批量视频，这里才会绑定到那条视频。";
    return;
  }
  batchQuickScopeHint.textContent = `当前正在快捷编辑：${activeVideo.file_name || activeVideo.id}。这里的修改只作用于这条视频。`;
  syncBatchQuickControlsFromMainForm();
}

async function refreshStatus() {
  try {
    const data = await request("/api/status");
    updateStatusChips(data);
    updateLogs(data.logs || []);
    updateJobBoard(data.jobs || []);
  } catch (error) {
    setBanner(String(error), "error");
  }
}

async function saveApiKey() {
  const apiKey = apiKeyInput.value.trim();
  if (!apiKey) {
    setBanner("请先输入 OpenAI API key。", "error");
    return;
  }
  try {
    await request("/api/save_api_key", {
      method: "POST",
      body: JSON.stringify({ api_key: apiKey }),
    });
    setBanner("API key 已保存到项目目录。", "success");
    loadVoiceSamples();
    refreshStatus();
  } catch (error) {
    setBanner(String(error), "error");
  }
}

async function scanBatchVideos() {
  try {
    const data = await request("/api/list_videos", {
      method: "POST",
      body: JSON.stringify({
        input_dir: inputDirInput.value.trim(),
        recursive_scan: recursiveScanCheckbox.checked,
      }),
    });
    const template = collectFormOverrides();
    batchVideos = (data.videos || []).map((video) => ({
      ...video,
      selected: true,
      overrides: structuredCloneSafe(template),
    }));
    activeBatchVideoId = batchVideos.length ? batchVideos[0].id : "";
    if (activeBatchVideoId) {
      loadBatchVideoIntoForm(activeBatchVideoId);
    }
    renderBatchVideoList();
    updateBatchPreview();
    updateSettingsScopeHint();
    updateBatchQuickSettingsState();
    setBanner(`已加载 ${batchVideos.length} 个批量视频。默认都进入"已处理视频"，不勾选的会复制到"未处理视频"。`, "success");
    saveBatchSession();
  } catch (error) {
    setBanner(String(error), "error");
  }
}

async function generateCurrentManifest() {
  if (!validateMusicSkipSettings()) {
    return;
  }
  if (isSingleMode()) {
    await generateSingleManifest();
    return;
  }
  await generateBatchManifest();
}

async function generateBatchManifest() {
  if (!batchVideos.length) {
    setBanner("请先扫描并加载批量视频。", "error");
    return;
  }
  syncActiveBatchVideoFromForm();
  autoFixBatchExtractMode();
  const selectedCount = batchVideos.filter((video) => video.selected).length;
  if (!selectedCount) {
    setBanner("请至少勾选一个视频再生成批量任务。", "error");
    return;
  }

  try {
      const payload = {
        input_dir: inputDirInput.value.trim(),
        recursive_scan: recursiveScanCheckbox.checked,
        manifest_path: manifestPathInput.value.trim(),
        output_root: outputRootInput.value.trim(),
        processed_subfolder_name: processedOutputSubfolderInput.value.trim() || "已处理视频",
        skipped_subfolder_name: skippedOutputSubfolderInput.value.trim() || "未处理视频",
        skipped_copy_root: musicSkipCopyRootInput.value.trim(),
        overrides: {},
        video_jobs: batchVideos.map((video) => ({
          id: video.id,
          input_path: video.video_path,
          selected: video.selected,
        overrides: video.overrides,
      })),
    };
    const data = await request("/api/generate_manifest", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    setBanner(
      `批量 Manifest 已生成。进入处理目录 ${data.selected_count || selectedCount} 条，进入未处理目录 ${data.skipped_count || 0} 条。`,
      "success",
    );
    manifestPathInput.value = data.manifest_path;
    refreshStatus();
  } catch (error) {
    setBanner(String(error), "error");
  }
}

async function generateSingleManifest() {
  const uploadedVideoPath = uploadedVideoPathInput.value.trim();
  if (!uploadedVideoPath) {
    setBanner("请先上传一个单视频样片。", "error");
    return;
  }
  try {
    await autoFixSingleExtractMode(uploadedVideoPath);
    const payload = {
      video_path: uploadedVideoPath,
      manifest_path: singleManifestPathInput.value.trim(),
      output_root: singleOutputRootInput.value.trim(),
      job_id: slugifyClient(stripExtension(getFileName(uploadedVideoPath))),
      overrides: collectFormOverrides(),
    };
    const data = await request("/api/generate_single_manifest", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    singleManifestPathInput.value = data.manifest_path;
    setBanner("单视频任务已生成。可以直接开始处理当前视频。", "success");
    refreshStatus();
  } catch (error) {
    setBanner(String(error), "error");
  }
}

async function runCurrentManifest() {
  const manifestPath = getActiveManifestPath();
  if (!manifestPath) {
    setBanner("请先生成当前任务。", "error");
    return;
  }
  try {
    await request("/api/run_manifest", {
      method: "POST",
      body: JSON.stringify({ manifest_path: manifestPath }),
    });
    setBanner(isSingleMode() ? "单视频任务已启动。" : "批处理已启动。", "success");
    refreshStatus();
  } catch (error) {
    setBanner(String(error), "error");
  }
}

async function stopRun() {
  try {
    await request("/api/stop_run", {
      method: "POST",
      body: JSON.stringify({}),
    });
    setBanner("已发送停止请求。当前步骤完成后会暂停任务。", "warn");
    refreshStatus();
  } catch (error) {
    setBanner(String(error), "error");
  }
}

async function rerunFailedJobs() {
  try {
    const data = await request("/api/rerun_failed", {
      method: "POST",
      body: JSON.stringify({}),
    });
    setBanner(`已加入失败任务重跑，本次共 ${data.job_count} 个视频。`, "success");
    refreshStatus();
  } catch (error) {
    setBanner(String(error), "error");
  }
}

async function loadVoiceSamples() {
  try {
    const data = await request("/api/voice_samples");
    voiceSamples = Array.isArray(data.samples) ? data.samples : [];
    renderVoiceSampleList();
    updateVoiceSampleSelectionHint();
  } catch (error) {
    voiceSampleList.innerHTML = '<div class="empty-state">试听缓存列表加载失败。</div>';
    voiceSampleInfo.textContent = String(error);
  }
}

async function loadLocalVoiceProfiles() {
  try {
    const data = await request("/api/local_voices");
    localVoiceProfiles = Array.isArray(data.voices) ? data.voices : [];
    renderLocalVoiceProfileOptions();
    syncLocalVoiceSelectionsFromForm();
    renderProviderVoiceOptions();
    updateLocalVoiceLibraryHint();
  } catch (error) {
    localVoiceProfiles = [];
    renderLocalVoiceProfileOptions();
    renderProviderVoiceOptions();
    updateLocalVoiceLibraryHint(String(error));
  }
}

async function saveLocalVoiceProfile(role) {
  const draft = getLocalVoiceDraft(role);
  if (!draft.path) {
    setBanner("请先为当前角色选一个参考音频路径，再保存到本地音色库。", "error");
    return;
  }
  try {
    const data = await request("/api/save_local_voice_profile", {
      method: "POST",
      body: JSON.stringify(draft),
    });
    localVoiceProfiles = Array.isArray(data.voices) ? data.voices : [];
    renderLocalVoiceProfileOptions();
    syncLocalVoiceSelectionsFromForm();
    renderProviderVoiceOptions();
    updateLocalVoiceLibraryHint();
    setBanner(`已保存 ${draft.name} 的本地音色资料。`, "success");
  } catch (error) {
    setBanner(String(error), "error");
  }
}

function getLocalVoiceDraft(role) {
  const roleConfig = getRoleReferenceFields(role);
  return {
    path: roleConfig.pathInput.value.trim(),
    prompt_text: roleConfig.promptTextInput.value.trim(),
    prompt_lang: gptSovitsPromptLangSelect.value || "zh",
    name: inferLocalVoiceName(roleConfig.pathInput.value.trim(), role),
  };
}

function inferLocalVoiceName(pathValue, role) {
  const matched = findLocalVoiceProfileByPath(pathValue);
  if (matched && matched.name) {
    return matched.name;
  }
  const fileName = getFileName(pathValue || "");
  if (fileName) {
    return stripExtension(fileName);
  }
  if (role === "question") {
    return "提问参考音";
  }
  if (role === "answer") {
    return "回答参考音";
  }
  return "默认参考音";
}

function renderLocalVoiceProfileOptions() {
  const profiles = Array.isArray(localVoiceProfiles) ? localVoiceProfiles : [];
  populateLocalVoiceSelect(
    gptSovitsVoicePresetSelect,
    profiles,
    "从本地音色库里选择",
  );
  populateLocalVoiceSelect(
    qaQuestionVoicePresetSelect,
    profiles,
    "跟随默认参考音",
  );
  populateLocalVoiceSelect(
    qaAnswerVoicePresetSelect,
    profiles,
    "跟随默认参考音",
  );
  updateLocalVoicePreviewButtons();
}

function renderProviderVoiceOptions(preferredSelections = null) {
  // When called without explicit preferences (e.g. from loadLocalVoiceProfiles),
  // snapshot current OpenAI selections so restoreOpenAiVoiceOptions won't reset
  // to stale cached values.
  if (!preferredSelections && ttsProviderSelect.value !== "gptsovits_local_api") {
    cacheCurrentOpenAiVoiceSelections();
  }
  if (ttsProviderSelect.value === "gptsovits_local_api") {
    const profiles = Array.isArray(localVoiceProfiles) ? localVoiceProfiles : [];
    populateProviderVoiceSelect(
      ttsVoiceSelect,
      profiles,
      "从本地音色库里选择默认参考音",
      preferredSelections?.default || "",
    );
    populateProviderVoiceSelect(
      qaQuestionVoiceSelect,
      profiles,
      "跟随默认参考音",
      preferredSelections?.question || "",
    );
    populateProviderVoiceSelect(
      qaAnswerVoiceSelect,
      profiles,
      "跟随默认参考音",
      preferredSelections?.answer || "",
    );
    syncProviderVoiceSelectionsFromLocalRefs(preferredSelections);
  } else {
    restoreOpenAiVoiceOptions(preferredSelections);
  }
  cloneSelectOptions(ttsVoiceSelect, batchQuickTtsVoiceSelect);
  cloneSelectOptions(qaQuestionVoiceSelect, batchQuickQuestionVoiceSelect);
  cloneSelectOptions(qaAnswerVoiceSelect, batchQuickAnswerVoiceSelect);
  syncBatchQuickControlsFromMainForm();
  updateVoiceSampleSelectionHint();
  updateBatchQuickVoicePreviewState();
}

function populateProviderVoiceSelect(select, profiles, emptyLabel, preferredValue) {
  const currentValue = preferredValue || select.value;
  select.innerHTML = "";
  const emptyOption = document.createElement("option");
  emptyOption.value = "";
  emptyOption.textContent = emptyLabel;
  select.appendChild(emptyOption);
  for (const profile of profiles) {
    const option = document.createElement("option");
    option.value = profile.id || profile.path || "";
    option.textContent = profile.has_prompt_text
      ? `${profile.name} - 已保存参考文本`
      : `${profile.name} - 仅有参考音频`;
    select.appendChild(option);
  }
  setSelectValue(select, currentValue, "");
}

function restoreOpenAiVoiceOptions(preferredSelections = null) {
  ttsVoiceSelect.innerHTML = OPENAI_TTS_VOICE_OPTIONS_HTML;
  qaQuestionVoiceSelect.innerHTML = OPENAI_QA_QUESTION_VOICE_OPTIONS_HTML;
  qaAnswerVoiceSelect.innerHTML = OPENAI_QA_ANSWER_VOICE_OPTIONS_HTML;
  setSelectValue(
    ttsVoiceSelect,
    preferredSelections?.default || cachedOpenAiVoiceSelections.default,
    DEFAULT_OPENAI_VOICE_SELECTIONS.default,
  );
  setSelectValue(
    qaQuestionVoiceSelect,
    preferredSelections?.question || cachedOpenAiVoiceSelections.question,
    DEFAULT_OPENAI_VOICE_SELECTIONS.question,
  );
  setSelectValue(
    qaAnswerVoiceSelect,
    preferredSelections?.answer || cachedOpenAiVoiceSelections.answer,
    DEFAULT_OPENAI_VOICE_SELECTIONS.answer,
  );
}

function cacheCurrentOpenAiVoiceSelections() {
  if (ttsProviderSelect.value === "gptsovits_local_api") {
    return;
  }
  cachedOpenAiVoiceSelections = {
    default: ttsVoiceSelect.value || cachedOpenAiVoiceSelections.default || DEFAULT_OPENAI_VOICE_SELECTIONS.default,
    question: qaQuestionVoiceSelect.value || cachedOpenAiVoiceSelections.question || DEFAULT_OPENAI_VOICE_SELECTIONS.question,
    answer: qaAnswerVoiceSelect.value || cachedOpenAiVoiceSelections.answer || DEFAULT_OPENAI_VOICE_SELECTIONS.answer,
  };
}

function populateLocalVoiceSelect(select, profiles, emptyLabel) {
  const currentValue = select.value;
  select.innerHTML = "";
  const emptyOption = document.createElement("option");
  emptyOption.value = "";
  emptyOption.textContent = emptyLabel;
  select.appendChild(emptyOption);
  for (const profile of profiles) {
    const option = document.createElement("option");
    option.value = profile.id || profile.path || "";
    option.textContent = profile.has_prompt_text
      ? `${profile.name} - 已保存参考文本`
      : `${profile.name} - 仅有参考音频`;
    select.appendChild(option);
  }
  if ([...select.options].some((option) => option.value === currentValue)) {
    select.value = currentValue;
  } else {
    select.value = "";
  }
}

function applyLocalVoicePreset(role) {
  const roleConfig = getRoleReferenceFields(role);
  const selectedId = roleConfig.presetSelect.value;
  if (!selectedId) {
    if (role === "default") {
      syncLocalVoiceSelectionsFromForm();
    }
    syncProviderVoiceSelectionsFromLocalRefs();
    updateLocalVoicePreviewButtons();
    onSettingsChanged();
    return;
  }
  const profile = localVoiceProfiles.find((item) => (item.id || "") === selectedId);
  if (!profile) {
    return;
  }
  roleConfig.pathInput.value = profile.path || "";
  if (profile.prompt_text) {
    roleConfig.promptTextInput.value = profile.prompt_text;
  }
  if (profile.prompt_lang) {
    gptSovitsPromptLangSelect.value = profile.prompt_lang;
  }
  if (role === "default") {
    syncLocalVoiceSelectionsFromForm();
  }
  syncProviderVoiceSelectionsFromLocalRefs();
  updateLocalVoiceLibraryHint();
  updateLocalVoicePreviewButtons();
  onSettingsChanged();
}

function syncLocalVoiceSelectionsFromForm() {
  syncLocalVoiceSelectWithPath(gptSovitsVoicePresetSelect, gptSovitsRefAudioPathInput.value.trim());
  syncLocalVoiceSelectWithPath(qaQuestionVoicePresetSelect, qaQuestionRefAudioPathInput.value.trim());
  syncLocalVoiceSelectWithPath(qaAnswerVoicePresetSelect, qaAnswerRefAudioPathInput.value.trim());
  syncProviderVoiceSelectionsFromLocalRefs();
}

function syncLocalVoiceSelectWithPath(select, pathValue) {
  const profile = findLocalVoiceProfileByPath(pathValue);
  select.value = profile ? (profile.id || "") : "";
}

function syncProviderVoiceSelectionsFromLocalRefs(preferredSelections = null) {
  if (ttsProviderSelect.value !== "gptsovits_local_api") {
    return;
  }
  syncProviderVoiceSelectWithPath(
    ttsVoiceSelect,
    gptSovitsVoicePresetSelect,
    gptSovitsRefAudioPathInput.value.trim(),
    preferredSelections?.default || "",
  );
  syncProviderVoiceSelectWithPath(
    qaQuestionVoiceSelect,
    qaQuestionVoicePresetSelect,
    qaQuestionRefAudioPathInput.value.trim(),
    preferredSelections?.question || "",
  );
  syncProviderVoiceSelectWithPath(
    qaAnswerVoiceSelect,
    qaAnswerVoicePresetSelect,
    qaAnswerRefAudioPathInput.value.trim(),
    preferredSelections?.answer || "",
  );
}

function syncProviderVoiceSelectWithPath(select, presetSelect, pathValue, preferredValue) {
  const preferred = presetSelect.value || preferredValue;
  if (hasSelectOption(select, preferred)) {
    select.value = preferred;
    return;
  }
  const profile = findLocalVoiceProfileByPath(pathValue);
  select.value = profile && hasSelectOption(select, profile.id || profile.path || "")
    ? (profile.id || profile.path || "")
    : "";
}

function applyTopVoiceSelectionToLocalProvider(role) {
  const topSelect = role === "question"
    ? qaQuestionVoiceSelect
    : role === "answer"
      ? qaAnswerVoiceSelect
      : ttsVoiceSelect;
  const roleConfig = getRoleReferenceFields(role);
  roleConfig.presetSelect.value = topSelect.value;
  applyLocalVoicePreset(role);
}

function setSelectValue(select, preferredValue, fallbackValue) {
  if (hasSelectOption(select, preferredValue)) {
    select.value = preferredValue;
    return;
  }
  if (hasSelectOption(select, fallbackValue)) {
    select.value = fallbackValue;
    return;
  }
  select.value = "";
}

function hasSelectOption(select, value) {
  return Boolean(value) && [...select.options].some((option) => option.value === value);
}

function findLocalVoiceProfileByPath(pathValue) {
  const normalized = normalizePathForMatch(pathValue);
  if (!normalized) {
    return null;
  }
  return localVoiceProfiles.find((item) => normalizePathForMatch(item.path || "") === normalized) || null;
}

function normalizePathForMatch(pathValue) {
  return String(pathValue || "").trim().replaceAll("/", "\\").toLowerCase();
}

function getRoleReferenceFields(role) {
  if (role === "question") {
    return {
      presetSelect: qaQuestionVoicePresetSelect,
      pathInput: qaQuestionRefAudioPathInput,
      promptTextInput: qaQuestionPromptTextInput,
    };
  }
  if (role === "answer") {
    return {
      presetSelect: qaAnswerVoicePresetSelect,
      pathInput: qaAnswerRefAudioPathInput,
      promptTextInput: qaAnswerPromptTextInput,
    };
  }
  return {
    presetSelect: gptSovitsVoicePresetSelect,
    pathInput: gptSovitsRefAudioPathInput,
    promptTextInput: gptSovitsPromptTextInput,
  };
}

function updateLocalVoiceLibraryHint(errorText = "") {
  if (!localVoiceLibraryHint) {
    return;
  }
  if (errorText) {
    localVoiceLibraryHint.textContent = `本地音色库加载失败：${errorText}`;
    return;
  }
  if (!localVoiceProfiles.length) {
    localVoiceLibraryHint.textContent = "当前还没发现可用参考音。程序默认会扫描 F:\\AI_Workspace\\voices。";
    return;
  }
  const withPromptText = localVoiceProfiles.filter((item) => item.has_prompt_text).length;
  localVoiceLibraryHint.textContent =
    `已发现 ${localVoiceProfiles.length} 条本地参考音，其中 ${withPromptText} 条已经保存了参考文本。选中后会自动把路径带进表单；如果某条还没保存参考文本，可以填好后点上面的保存按钮。`;
}

async function generateVoiceSamples(mode) {
  if (ttsProviderSelect.value !== "openai_speech") {
    setBanner("当前选择的是本地 GPT-SoVITS，OpenAI 音色试听库暂不适用。", "warn");
    return;
  }
  const currentVoice = ttsVoiceSelect.value;
  const voices = mode === "current" ? [currentVoice] : [];
  try {
    const data = await request("/api/generate_voice_samples", {
      method: "POST",
      body: JSON.stringify({ voices }),
    });
    const generated = Array.isArray(data.generated) ? data.generated : [];
    voiceSamples = Array.isArray(data.samples) ? data.samples : [];
    renderVoiceSampleList();
    updateVoiceSampleSelectionHint();
    if (mode === "current" && generated.includes(currentVoice)) {
      playVoiceSample(currentVoice);
    }
    const message =
      mode === "current"
        ? generated.length
          ? `当前音色 ${currentVoice} 的试听已缓存到本地。`
          : `当前音色 ${currentVoice} 已有本地缓存，直接播放即可。`
        : generated.length
          ? `已生成 ${generated.length} 个音色的本地试听缓存。`
          : "全部音色本地试听缓存都已经存在。";
    setBanner(message, "success");
  } catch (error) {
    setBanner(String(error), "error");
  }
}

async function uploadSingleVideo() {
  const file = singleVideoFileInput.files && singleVideoFileInput.files[0];
  if (!file) {
    setBanner("请先选择一个本地视频文件。", "error");
    return;
  }

  try {
    const response = await fetch("/api/upload_video", {
      method: "POST",
      headers: {
        "X-Filename": encodeURIComponent(file.name),
        "Content-Type": "application/octet-stream",
      },
      body: file,
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "上传失败");
    }
    uploadedVideoPathInput.value = data.video_path || "";
    ensureSinglePathDefaults(file.name);
    updateSingleOutputPreview();
    setBanner("单视频样片已上传到审核区。", "success");
    refreshStatus();
  } catch (error) {
    setBanner(String(error), "error");
  }
}

async function inspectSingleVideo() {
  const videoPath = uploadedVideoPathInput.value.trim();
  if (!videoPath) {
    setBanner("请先上传一个单视频样片。", "error");
    return;
  }

  try {
    const inspection = await inspectSingleVideoData(videoPath);
    singleInspectInfo.textContent = renderInspectionText(inspection || {});
    setBanner("源视频信息已更新。", "success");
  } catch (error) {
    setBanner(String(error), "error");
  }
}

async function inspectSingleVideoData(videoPath) {
  const data = await request("/api/inspect_video", {
    method: "POST",
    body: JSON.stringify({ video_path: videoPath }),
  });
  lastSingleInspection = data.inspection || null;
  return lastSingleInspection;
}

function onSettingsChanged() {
  syncLocalVoiceSelectionsFromForm();
  updateTranslationUI();
  if (!isSingleMode()) {
    syncActiveBatchVideoFromForm();
    renderBatchVideoList();
    updateBatchPreview();
    saveBatchSession();
  }
  updateBatchQuickSettingsState();
  updateSingleOutputPreview();
  updateSettingsScopeHint();
}

function collectFormOverrides() {
  const translateBatchSize = normalizePositiveInteger(translateBatchSizeInput.value, 40);
  const translationEnabled = translateEnabledCheckbox.checked;
  const effectiveStopStage = translationEnabled ? stopAfterStageSelect.value : "source";
  const enableTranslatedOutputs = translationEnabled;
  const renderDubbedVideo = enableTranslatedOutputs && renderDubbedCheckbox.checked;
  const effectiveAudioMixMode = resolveClientAudioMixMode();
  const effectiveOriginalAudioVolume = renderDubbedVideo ? 0 : Number(originalAudioVolumeInput.value);
  const effectiveTtsGain = normalizeBoundedFloat(ttsGainInput.value, 2.5, 0.5, 3.0);
  const enableAudioSeparation = Boolean(enableAudioSeparationCheckbox.checked && renderDubbedVideo);
  const keepSeparatedBgmForMix = Boolean(
    enableAudioSeparation && keepSeparatedBgmForMixCheckbox.checked,
  );
  const useSeparatedVocalAsReference = Boolean(
    enableAudioSeparation && useSeparatedVocalAsReferenceCheckbox.checked,
  );

  return {
    subtitle_mode: subtitleModeSelect.value,
    source_language: sourceLangSelect.value,
    target_language: targetLangSelect.value,
    skip_translation: !translationEnabled,
    stop_after_stage: effectiveStopStage,
    mask_mode: maskModeSelect.value,
    mask_bottom_ratio: Number(maskBottomRatioInput.value),
    translate_mode: translateModeSelect.value,
    render_dubbed_video: renderDubbedVideo,
    render_hard_subtitle_video: enableTranslatedOutputs && renderHardCheckbox.checked,
    render_soft_subtitle_video: enableTranslatedOutputs && renderSoftCheckbox.checked,
    overlay_subtitles: overlaySubtitlesCheckbox.checked,
    overwrite: overwriteCheckbox.checked,
    tts_provider: ttsProviderSelect.value,
    tts_voice: ttsVoiceSelect.value,
    tts_voice_profile: ttsProfileSelect.value,
    tts_timing_mode: ttsTimingSelect.value,
    tts_gain: effectiveTtsGain,
    gptsovits_api_url: gptSovitsApiUrlInput.value.trim(),
    gptsovits_ref_audio_path: gptSovitsRefAudioPathInput.value.trim(),
    gptsovits_prompt_text: gptSovitsPromptTextInput.value.trim(),
    gptsovits_prompt_lang: gptSovitsPromptLangSelect.value,
    gptsovits_text_lang: gptSovitsTextLangSelect.value,
    gptsovits_speed_factor: normalizeBoundedFloat(gptSovitsSpeedFactorInput.value, 1.0, 0.5, 1.8),
    gptsovits_text_split_method: gptSovitsTextSplitMethodSelect.value,
    qa_dual_voice_mode: qaDualVoiceModeSelect.value,
    qa_question_tts_voice: qaQuestionVoiceSelect.value,
    qa_question_tts_voice_profile: qaQuestionProfileSelect.value,
    qa_answer_tts_voice: qaAnswerVoiceSelect.value,
    qa_answer_tts_voice_profile: qaAnswerProfileSelect.value,
    qa_question_ref_audio_path: qaQuestionRefAudioPathInput.value.trim(),
    qa_question_prompt_text: qaQuestionPromptTextInput.value.trim(),
    qa_answer_ref_audio_path: qaAnswerRefAudioPathInput.value.trim(),
    qa_answer_prompt_text: qaAnswerPromptTextInput.value.trim(),
    qa_overlap_strategy: qaOverlapStrategySelect.value,
    audio_mix_mode: effectiveAudioMixMode,
    original_audio_volume: effectiveOriginalAudioVolume,
    enable_audio_separation: enableAudioSeparation,
    keep_separated_bgm_for_mix: keepSeparatedBgmForMix,
    use_separated_vocal_as_reference: useSeparatedVocalAsReference,
    separated_bgm_volume: normalizeBoundedFloat(separatedBgmVolumeInput.value, 0.3, 0, 1.5),
    translate_batch_size: translateBatchSize,
    auto_skip_music_only: autoSkipMusicOnlyCheckbox.checked,
    music_skip_copy_root: musicSkipCopyRootInput.value.trim(),
    music_skip_relative_to: musicSkipRelativeToInput.value.trim(),
    music_skip_subfolder_name: musicSkipSubfolderNameInput.value.trim(),
    voice_reference_platform: externalVoicePlatformSelect.value,
    voice_reference_name: externalVoiceNameInput.value.trim(),
    voice_reference_id: externalVoiceIdInput.value.trim(),
    voice_reference_note: externalVoiceNoteInput.value.trim(),
  };
}

function applyOverridesToForm(overrides) {
  const config = overrides || {};
  subtitleModeSelect.value = config.subtitle_mode || "auto";
  sourceLangSelect.value = config.source_language || "zh";
  targetLangSelect.value = config.target_language || "en";
  translateEnabledCheckbox.checked = !config.skip_translation;
  stopAfterStageSelect.value = config.stop_after_stage || (translateEnabledCheckbox.checked ? "complete" : "source");
  maskModeSelect.value = config.mask_mode || "black_bar";
  maskBottomRatioInput.value = String(config.mask_bottom_ratio ?? 0.18);
  translateModeSelect.value = config.translate_mode || "whole_file";
  renderDubbedCheckbox.checked = Boolean(config.render_dubbed_video);
  renderHardCheckbox.checked = Boolean(config.render_hard_subtitle_video);
  renderSoftCheckbox.checked = Boolean(config.render_soft_subtitle_video);
  overlaySubtitlesCheckbox.checked = config.overlay_subtitles !== false;
  overwriteCheckbox.checked = Boolean(config.overwrite);
  ttsProviderSelect.value = config.tts_provider || "openai_speech";
  const preferredProviderVoices = {
    default: config.tts_voice || "",
    question: config.qa_question_tts_voice || "",
    answer: config.qa_answer_tts_voice || "",
  };
  ttsTimingSelect.value = config.tts_timing_mode || "fit";
  ttsGainInput.value = normalizeBoundedFloat(config.tts_gain, 2.5, 0.5, 3.0).toFixed(2);
  gptSovitsApiUrlInput.value = config.gptsovits_api_url || "http://127.0.0.1:9880/tts";
  gptSovitsRefAudioPathInput.value = config.gptsovits_ref_audio_path || "";
  gptSovitsPromptTextInput.value = config.gptsovits_prompt_text || "";
  gptSovitsPromptLangSelect.value = config.gptsovits_prompt_lang || "zh";
  gptSovitsTextLangSelect.value = config.gptsovits_text_lang || "";
  gptSovitsSpeedFactorInput.value = normalizeBoundedFloat(config.gptsovits_speed_factor, 1.0, 0.5, 1.8).toFixed(2);
  gptSovitsTextSplitMethodSelect.value = config.gptsovits_text_split_method || "cut5";
  qaDualVoiceModeSelect.value = config.qa_dual_voice_mode || "auto";
  qaQuestionProfileSelect.value = config.qa_question_tts_voice_profile || "soothing_female";
  qaAnswerProfileSelect.value = config.qa_answer_tts_voice_profile || "cinematic_baritone";
  qaQuestionRefAudioPathInput.value = config.qa_question_ref_audio_path || "";
  qaQuestionPromptTextInput.value = config.qa_question_prompt_text || "";
  qaAnswerRefAudioPathInput.value = config.qa_answer_ref_audio_path || "";
  qaAnswerPromptTextInput.value = config.qa_answer_prompt_text || "";
  qaOverlapStrategySelect.value = config.qa_overlap_strategy || "trim";
  audioMixSelect.value = config.audio_mix_mode || "keep_original";
  originalAudioVolumeInput.value = String(config.original_audio_volume ?? 0);
  enableAudioSeparationCheckbox.checked = Boolean(config.enable_audio_separation);
  keepSeparatedBgmForMixCheckbox.checked = Boolean(config.keep_separated_bgm_for_mix);
  useSeparatedVocalAsReferenceCheckbox.checked = Boolean(config.use_separated_vocal_as_reference);
  separatedBgmVolumeInput.value = normalizeBoundedFloat(
    config.separated_bgm_volume,
    0.3,
    0,
    1.5,
  ).toFixed(2);
  translateBatchSizeInput.value = String(config.translate_batch_size || 40);
  autoSkipMusicOnlyCheckbox.checked = Boolean(config.auto_skip_music_only);
  musicSkipCopyRootInput.value = config.music_skip_copy_root || "";
  musicSkipRelativeToInput.value = config.music_skip_relative_to || "";
  musicSkipSubfolderNameInput.value = config.music_skip_subfolder_name || "无需处理";
  externalVoicePlatformSelect.value = config.voice_reference_platform || "none";
  externalVoiceNameInput.value = config.voice_reference_name || "";
  externalVoiceIdInput.value = config.voice_reference_id || "";
  externalVoiceNoteInput.value = config.voice_reference_note || "";
  syncLocalVoiceSelectionsFromForm();
  renderProviderVoiceOptions(preferredProviderVoices);
  if (ttsProviderSelect.value !== "gptsovits_local_api") {
    setSelectValue(ttsVoiceSelect, preferredProviderVoices.default, DEFAULT_OPENAI_VOICE_SELECTIONS.default);
    setSelectValue(
      qaQuestionVoiceSelect,
      preferredProviderVoices.question,
      DEFAULT_OPENAI_VOICE_SELECTIONS.question,
    );
    setSelectValue(
      qaAnswerVoiceSelect,
      preferredProviderVoices.answer,
      DEFAULT_OPENAI_VOICE_SELECTIONS.answer,
    );
    cacheCurrentOpenAiVoiceSelections();
  }
  syncBatchQuickControlsFromMainForm();
  updateTranslationUI();
}

function syncActiveBatchVideoFromForm() {
  if (isSingleMode() || !activeBatchVideoId) {
    return;
  }
  const active = batchVideos.find((video) => video.id === activeBatchVideoId);
  if (!active) {
    return;
  }
  active.overrides = collectFormOverrides();
}

function applyCurrentSettingsToCheckedVideos() {
  if (!batchVideos.length) {
    setBanner("请先扫描并加载批量视频。", "error");
    return;
  }
  const currentOverrides = collectFormOverrides();
  let changedCount = 0;
  for (const video of batchVideos) {
    if (!video.selected) {
      continue;
    }
    video.overrides = structuredCloneSafe(currentOverrides);
    changedCount += 1;
  }
  renderBatchVideoList();
  updateBatchPreview();
  setBanner(`已把当前设置应用到 ${changedCount} 个已勾选视频。`, "success");
  saveBatchSession();
}

function selectBatchVideo(videoId) {
  if (!videoId) {
    return;
  }
  syncActiveBatchVideoFromForm();
  activeBatchVideoId = videoId;
  loadBatchVideoIntoForm(videoId);
  renderBatchVideoList();
  updateBatchPreview();
  updateBatchQuickSettingsState();
  updateSettingsScopeHint();
  saveBatchSession();
}

function loadBatchVideoIntoForm(videoId) {
  const video = batchVideos.find((item) => item.id === videoId);
  if (!video) {
    return;
  }
  applyOverridesToForm(video.overrides || {});
}

function toggleBatchVideoSelection(videoId) {
  const video = batchVideos.find((item) => item.id === videoId);
  if (!video) {
    return;
  }
  video.selected = !video.selected;
  renderBatchVideoList();
  updateBatchPreview();
  updateBatchQuickSettingsState();
  saveBatchSession();
}

function renderBatchVideoList() {
  if (!batchVideos.length) {
    batchVideoList.innerHTML = '<div class="empty-state">先点“扫描并加载批量视频”，这里才会显示可勾选、可预览、可逐条设置的视频列表。勾选表示“进入处理目录”，不勾选表示“复制到未处理目录”。</div>';
    return;
  }

  batchVideoList.innerHTML = batchVideos
    .map((video) => {
      const overrides = video.overrides || {};
      const outputMode = overrides.render_dubbed_video ? "英文配音" : "仅字幕";
      const subtitleMode = overrides.render_hard_subtitle_video
        ? "硬字幕替换"
        : overrides.render_soft_subtitle_video
          ? "软字幕"
          : "无字幕输出";
      const voiceLabel = overrides.render_dubbed_video ? (overrides.tts_voice || "cedar") : "未配音";
      const routeLabel = video.selected ? "进入已处理视频" : "复制到未处理视频";
        return `
          <article class="batch-video-card ${video.id === activeBatchVideoId ? "active" : ""} ${video.selected ? "" : "off"}" data-video-id="${escapeHtml(video.id)}">
            <input type="checkbox" ${video.selected ? "checked" : ""} data-video-toggle="${escapeHtml(video.id)}" />
            <div>
              <h3>${escapeHtml(video.file_name || video.id)}</h3>
              <p>${escapeHtml(video.relative_path || video.video_path || "")}</p>
              <p>时长 ${escapeHtml(formatDuration(video.duration_seconds))} | 可提取字幕流 ${escapeHtml(String(video.subtitle_stream_count || 0))} | 音轨 ${video.has_audio ? "有" : "无"}</p>
              <p>${escapeHtml(outputMode)} | ${escapeHtml(subtitleMode)} | 声音 ${escapeHtml(voiceLabel)}</p>
              <p>${escapeHtml(routeLabel)}</p>
            </div>
          <div class="batch-video-side">
            <span class="batch-video-tag ${video.selected ? "process" : "skip"}">${video.selected ? "处理" : "未处理"}</span>
            <span class="batch-video-tag">${escapeHtml(video.id)}</span>
          </div>
        </article>
      `;
    })
    .join("");

  for (const card of batchVideoList.querySelectorAll(".batch-video-card")) {
    card.addEventListener("click", (event) => {
      if (event.target instanceof HTMLInputElement) {
        return;
      }
      selectBatchVideo(card.dataset.videoId || "");
    });
  }
  for (const checkbox of batchVideoList.querySelectorAll("[data-video-toggle]")) {
    checkbox.addEventListener("click", (event) => {
      event.stopPropagation();
      toggleBatchVideoSelection(checkbox.dataset.videoToggle || "");
    });
  }
}

function renderVoiceSampleList() {
  if (!voiceSamples.length) {
    voiceSampleList.innerHTML = '<div class="empty-state">当前还没有本地音色试听缓存。</div>';
    return;
  }

  voiceSampleList.innerHTML = voiceSamples
    .map((sample) => {
      const selected = sample.voice === ttsVoiceSelect.value;
      return `
        <article class="voice-sample-item">
          <div>
            <h4>${escapeHtml(sample.voice)}${selected ? " · 当前选中" : ""}</h4>
            <p>${escapeHtml(sample.label || "")}</p>
            <p>${sample.available ? "已缓存到本地，可反复试听，不再重复消耗 token。" : "还没有本地缓存，首次生成会调用一次 API。"}</p>
          </div>
          <div class="voice-sample-actions">
            <button
              type="button"
              class="artifact-action-btn ${activeVoiceSample === sample.voice ? "active" : ""}"
              data-voice-play="${escapeHtml(sample.voice)}"
              ${sample.available ? "" : "disabled"}
            >
              试听
            </button>
          </div>
        </article>
      `;
    })
    .join("");

  for (const button of voiceSampleList.querySelectorAll("[data-voice-play]")) {
    button.addEventListener("click", () => {
      playVoiceSample(button.dataset.voicePlay || "");
    });
  }
}

function updateBatchPreview() {
  const video = batchVideos.find((item) => item.id === activeBatchVideoId);
  if (!video) {
    batchPreview.removeAttribute("src");
    batchPreview.load();
    batchInspectInfo.textContent = "扫描视频目录后，这里会显示当前选中视频的信息。注意：画面里看得见中文字幕，不等于文件里一定有可提取字幕流。";
    updateBatchOutputPreview();
    return;
  }
  if (batchPreview.src !== `${window.location.origin}${video.preview_url}`) {
    batchPreview.src = video.preview_url;
    batchPreview.load();
  }
  batchInspectInfo.textContent = renderInspectionText(video);
  updateBatchOutputPreview();
}

function handleSingleVideoSelection() {
  const file = singleVideoFileInput.files && singleVideoFileInput.files[0];
  if (!file) {
    uploadedVideoPathInput.value = "";
    lastSingleInspection = null;
    singlePreview.removeAttribute("src");
    singlePreview.load();
    singleInspectInfo.textContent = "上传或选择一个视频后，这里会显示时长、音轨，以及可提取的内嵌字幕流信息。注意：画面里看得见中文字幕，不等于文件里一定有可提取字幕流。";
    updateSingleOutputPreview();
    return;
  }

  if (singlePreviewUrl) {
    URL.revokeObjectURL(singlePreviewUrl);
  }
  singlePreviewUrl = URL.createObjectURL(file);
  singlePreview.src = singlePreviewUrl;
  singlePreview.load();
  singleInspectInfo.textContent = `已选择文件：${file.name}\n文件大小：${formatBytes(file.size)}\n先点“上传到审核区”，再点“检查源视频信息”。`;
  ensureSinglePathDefaults(file.name);
  updateSingleOutputPreview();
}

function ensureSinglePathDefaults(fileName) {
  const stem = stripExtension(fileName || "review_video");
  const slug = slugifyClient(stem || "review_video");
  if (!singleManifestPathInput.value.trim() || singleManifestPathInput.value.includes("review_job.toml")) {
    singleManifestPathInput.value = `${PROJECT_ROOT_WINDOWS}\\single_jobs\\${slug}\\job.toml`;
  }
  if (!singleOutputRootInput.value.trim() || singleOutputRootInput.value.includes("single_review")) {
    singleOutputRootInput.value = `${PROJECT_ROOT_WINDOWS}\\video_output\\single_review\\${slug}`;
  }
}

function getActiveManifestPath() {
  return isSingleMode() ? singleManifestPathInput.value.trim() : manifestPathInput.value.trim();
}

function syncBatchManifestPath() {
  const inputDir = inputDirInput.value.trim();
  const currentManifest = manifestPathInput.value.trim();
  if (!inputDir) {
    return;
  }

  const looksDefault =
    !currentManifest ||
    currentManifest === `${LEGACY_PROJECT_ROOT_WINDOWS}\\batch_jobs.toml` ||
    currentManifest === `${PROJECT_ROOT_WINDOWS}\\batch_jobs.toml` ||
    currentManifest.endsWith("\\batch_jobs.toml");

  if (looksDefault) {
    manifestPathInput.value = `${inputDir}\\batch_jobs.toml`;
  }

  if (!musicSkipRelativeToInput.value.trim()) {
    musicSkipRelativeToInput.value = inputDir;
  }
  updateBatchOutputPreview();
}

function migrateLegacyPathValue(rawValue) {
  if (!rawValue || typeof rawValue !== "string") {
    return rawValue;
  }
  if (rawValue.startsWith(LEGACY_PROJECT_ROOT_WINDOWS)) {
    return PROJECT_ROOT_WINDOWS + rawValue.slice(LEGACY_PROJECT_ROOT_WINDOWS.length);
  }
  return rawValue;
}

function migrateLegacyProjectPaths() {
  manifestPathInput.value = migrateLegacyPathValue(manifestPathInput.value);
  outputRootInput.value = migrateLegacyPathValue(outputRootInput.value);
  uploadedVideoPathInput.value = migrateLegacyPathValue(uploadedVideoPathInput.value);
  singleManifestPathInput.value = migrateLegacyPathValue(singleManifestPathInput.value);
  singleOutputRootInput.value = migrateLegacyPathValue(singleOutputRootInput.value);
  gptSovitsRefAudioPathInput.value = migrateLegacyPathValue(gptSovitsRefAudioPathInput.value);
  qaQuestionRefAudioPathInput.value = migrateLegacyPathValue(qaQuestionRefAudioPathInput.value);
  qaAnswerRefAudioPathInput.value = migrateLegacyPathValue(qaAnswerRefAudioPathInput.value);
}

function validateMusicSkipSettings() {
  if (!autoSkipMusicOnlyCheckbox.checked) {
    return true;
  }
  if (!musicSkipCopyRootInput.value.trim() && !outputRootInput.value.trim()) {
    setBanner("已勾选“自动跳过纯音乐 / 歌曲类视频”，请先填写输出目录，或单独填写“无需处理复制目标根目录”。", "error");
    return false;
  }
  return true;
}

function updateModeUI() {
  const singleMode = isSingleMode();
  batchSection.classList.toggle("hidden", singleMode);
  singleSection.classList.toggle("hidden", !singleMode);

  if (singleMode) {
    actionModeHint.textContent = "当前是单视频审核模式。建议先上传样片，预览并检查源视频，再生成当前任务。";
    generateManifestBtn.textContent = "生成单视频任务";
    runManifestBtn.textContent = "开始处理当前视频";
  } else {
    actionModeHint.textContent = "当前是批量处理模式。先扫描批量视频，勾选要处理的条目；未勾选条目会直接复制到\u201c未处理视频\u201d目录。";
    generateManifestBtn.textContent = "生成批量 Manifest";
    runManifestBtn.textContent = "开始批处理";
    if (!batchVideos.length) {
      loadBatchSession();
    }
    if (activeBatchVideoId) {
      loadBatchVideoIntoForm(activeBatchVideoId);
    }
  }
  updateSettingsScopeHint();
  updateBatchQuickSettingsState();
  updateBatchOutputPreview();
  updateSingleOutputPreview();
}

function updateSettingsScopeHint() {
  if (isSingleMode()) {
    settingsScopeHint.textContent = "当前参数会作用于单视频审核任务。";
    return;
  }
  if (activeBatchVideoId) {
    const video = batchVideos.find((item) => item.id === activeBatchVideoId);
    settingsScopeHint.textContent = `当前参数只会作用于批量列表里当前选中的视频：${video ? video.file_name : activeBatchVideoId}。勾选表示进入“已处理视频”，不勾选表示复制到“未处理视频”。`;
  } else {
    settingsScopeHint.textContent = "当前是批量模式。先扫描视频并点选某个视频，下面的参数才会绑定到那条视频。";
  }
}

function updateTranslateModeUI() {
  const chunked = translateModeSelect.value === "chunked";
  const translationEnabled = translateEnabledCheckbox.checked;
  translateBatchSizeInput.disabled = !translationEnabled || !chunked;
  translateBatchSizeInput.closest("label").style.opacity = translationEnabled && chunked ? "1" : "0.6";
}

function updateTranslationUI() {
  const translationEnabled = translateEnabledCheckbox.checked;
  const translationFields = [
    targetLangSelect,
    translateModeSelect,
    translateBatchSizeInput,
    renderDubbedCheckbox,
    renderHardCheckbox,
    renderSoftCheckbox,
  ];

  for (const field of translationFields) {
    field.disabled = !translationEnabled;
    const label = field.closest("label");
    if (label) {
      label.style.opacity = translationEnabled ? "1" : "0.55";
    }
  }

  if (!translationEnabled) {
    stopAfterStageSelect.value = "source";
  }

  updateTranslateModeUI();
  updateDubbingUI();
  updateSingleOutputPreview();
}

function applySelectedPreset() {
  const preset = processingPresetSelect.value;
  if (preset === "custom_manual") {
    updateTranslationUI();
    if (!isSingleMode()) {
      syncActiveBatchVideoFromForm();
      renderBatchVideoList();
      updateBatchPreview();
    }
    updateSingleOutputPreview();
    updateSettingsScopeHint();
    return;
  }

  translateEnabledCheckbox.checked = true;

  if (preset === "powerful_male") {
    renderDubbedCheckbox.checked = true;
    renderHardCheckbox.checked = true;
    renderSoftCheckbox.checked = true;
    overlaySubtitlesCheckbox.checked = true;
    ttsVoiceSelect.value = "cedar";
    ttsProfileSelect.value = "cinematic_baritone";
    ttsTimingSelect.value = "fit";
    ttsGainInput.value = "2.50";
    qaDualVoiceModeSelect.value = "auto";
    qaQuestionVoiceSelect.value = "shimmer";
    qaQuestionProfileSelect.value = "soothing_female";
    qaAnswerVoiceSelect.value = "cedar";
    qaAnswerProfileSelect.value = "cinematic_baritone";
    qaOverlapStrategySelect.value = "trim";
    audioMixSelect.value = "tts_only";
    originalAudioVolumeInput.value = "0.00";
  } else if (preset === "soothing_female") {
    renderDubbedCheckbox.checked = true;
    renderHardCheckbox.checked = true;
    renderSoftCheckbox.checked = true;
    overlaySubtitlesCheckbox.checked = true;
    ttsVoiceSelect.value = "shimmer";
    ttsProfileSelect.value = "soothing_female";
    ttsTimingSelect.value = "fit";
    ttsGainInput.value = "2.50";
    qaDualVoiceModeSelect.value = "auto";
    qaQuestionVoiceSelect.value = "shimmer";
    qaQuestionProfileSelect.value = "soothing_female";
    qaAnswerVoiceSelect.value = "cedar";
    qaAnswerProfileSelect.value = "cinematic_baritone";
    qaOverlapStrategySelect.value = "trim";
    audioMixSelect.value = "tts_only";
    originalAudioVolumeInput.value = "0.00";
  } else if (preset === "subtitle_only_music") {
    renderDubbedCheckbox.checked = false;
    renderHardCheckbox.checked = true;
    renderSoftCheckbox.checked = true;
    overlaySubtitlesCheckbox.checked = true;
    ttsGainInput.value = "2.50";
    qaDualVoiceModeSelect.value = "auto";
    qaQuestionVoiceSelect.value = "shimmer";
    qaQuestionProfileSelect.value = "soothing_female";
    qaAnswerVoiceSelect.value = "cedar";
    qaAnswerProfileSelect.value = "cinematic_baritone";
    qaOverlapStrategySelect.value = "trim";
    audioMixSelect.value = "keep_original";
    originalAudioVolumeInput.value = "1.00";
  } else if (preset === "neutral_explainer") {
    renderDubbedCheckbox.checked = true;
    renderHardCheckbox.checked = true;
    renderSoftCheckbox.checked = true;
    overlaySubtitlesCheckbox.checked = true;
    ttsVoiceSelect.value = "marin";
    ttsProfileSelect.value = "neutral_explainer";
    ttsTimingSelect.value = "fit";
    ttsGainInput.value = "2.50";
    qaDualVoiceModeSelect.value = "auto";
    qaQuestionVoiceSelect.value = "shimmer";
    qaQuestionProfileSelect.value = "soothing_female";
    qaAnswerVoiceSelect.value = "cedar";
    qaAnswerProfileSelect.value = "cinematic_baritone";
    qaOverlapStrategySelect.value = "trim";
    audioMixSelect.value = "tts_only";
    originalAudioVolumeInput.value = "0.00";
  } else if (preset === "fast_male") {
    renderDubbedCheckbox.checked = true;
    renderHardCheckbox.checked = true;
    renderSoftCheckbox.checked = true;
    overlaySubtitlesCheckbox.checked = true;
    ttsVoiceSelect.value = "echo";
    ttsProfileSelect.value = "fast_energetic";
    ttsTimingSelect.value = "fit";
    ttsGainInput.value = "2.50";
    qaDualVoiceModeSelect.value = "auto";
    qaQuestionVoiceSelect.value = "nova";
    qaQuestionProfileSelect.value = "bright_female_fast";
    qaAnswerVoiceSelect.value = "echo";
    qaAnswerProfileSelect.value = "fast_energetic";
    qaOverlapStrategySelect.value = "trim";
    audioMixSelect.value = "tts_only";
    originalAudioVolumeInput.value = "0.00";
  } else if (preset === "fast_female") {
    renderDubbedCheckbox.checked = true;
    renderHardCheckbox.checked = true;
    renderSoftCheckbox.checked = true;
    overlaySubtitlesCheckbox.checked = true;
    ttsVoiceSelect.value = "nova";
    ttsProfileSelect.value = "bright_female_fast";
    ttsTimingSelect.value = "fit";
    ttsGainInput.value = "2.50";
    qaDualVoiceModeSelect.value = "auto";
    qaQuestionVoiceSelect.value = "nova";
    qaQuestionProfileSelect.value = "bright_female_fast";
    qaAnswerVoiceSelect.value = "echo";
    qaAnswerProfileSelect.value = "fast_energetic";
    qaOverlapStrategySelect.value = "trim";
    audioMixSelect.value = "tts_only";
    originalAudioVolumeInput.value = "0.00";
  } else if (preset === "dynamic_narrator") {
    renderDubbedCheckbox.checked = true;
    renderHardCheckbox.checked = true;
    renderSoftCheckbox.checked = true;
    overlaySubtitlesCheckbox.checked = true;
    ttsVoiceSelect.value = "fable";
    ttsProfileSelect.value = "rapid_storyteller";
    ttsTimingSelect.value = "fit";
    ttsGainInput.value = "2.50";
    qaDualVoiceModeSelect.value = "auto";
    qaQuestionVoiceSelect.value = "nova";
    qaQuestionProfileSelect.value = "bright_female_fast";
    qaAnswerVoiceSelect.value = "fable";
    qaAnswerProfileSelect.value = "rapid_storyteller";
    qaOverlapStrategySelect.value = "trim";
    audioMixSelect.value = "tts_only";
    originalAudioVolumeInput.value = "0.00";
  }

  cacheCurrentOpenAiVoiceSelections();

  updateTranslationUI();
  if (!isSingleMode()) {
    syncActiveBatchVideoFromForm();
    renderBatchVideoList();
    updateBatchPreview();
  }
  updateSingleOutputPreview();
  updateSettingsScopeHint();
}

function updateStatusChips(data) {
  const env = data.environment || {};
  ffmpegStatus.textContent = env.ffmpeg ? "FFmpeg: ready" : "FFmpeg: missing";
  ffprobeStatus.textContent = env.ffprobe ? "FFprobe: ready" : "FFprobe: missing";
  apiStatus.textContent = env.api_key_configured ? "API Key: configured" : "API Key: missing";
  runStatus.textContent = data.stop_requested ? "Queue: stopping" : data.running ? "Queue: running" : "Queue: idle";
  updateActionButtons(data);
}

function updateActionButtons(data) {
  const jobs = Array.isArray(data.jobs) ? data.jobs : [];
  const hasFailed = jobs.some((job) => job.status === "error");
  const running = Boolean(data.running);
  const stopping = Boolean(data.stop_requested);

  generateManifestBtn.disabled = running;
  runManifestBtn.disabled = running;
  stopRunBtn.disabled = !running || stopping;
  stopRunBtn.textContent = stopping ? "正在停止..." : "停止当前任务";
  rerunFailedBtn.disabled = running || !hasFailed || !data.last_manifest;
  refreshStatusBtn.disabled = false;
  uploadSingleBtn.disabled = running;
  inspectSingleBtn.disabled = running || !uploadedVideoPathInput.value.trim();
  scanBatchBtn.disabled = running;
  applySelectedToCheckedBtn.disabled = running || !batchVideos.length;
}

function updateLogs(logs) {
  if (!Array.isArray(logs)) {
    return;
  }
  logOutput.textContent = logs.join("\n");
  logOutput.scrollTop = logOutput.scrollHeight;
}

function updateJobBoard(jobs) {
  latestJobs = Array.isArray(jobs) ? jobs : [];
  if (!Array.isArray(jobs) || jobs.length === 0) {
    jobBoard.innerHTML = '<div class="empty-state">生成任务并启动处理后，这里会显示每个视频的步骤状态。</div>';
    clearResultPreview();
    return;
  }

  jobBoard.innerHTML = jobs.map(renderJobCard).join("");
  bindPreviewButtons();
  syncResultPreview(jobs);
}

function updateDubbingUI() {
  const translationEnabled = translateEnabledCheckbox.checked;
  const dubbingEnabled = translationEnabled && renderDubbedCheckbox.checked;
  const dualVoiceEnabled = dubbingEnabled && qaDualVoiceModeSelect.value !== "off";
  const usingGptSovits = ttsProviderSelect.value === "gptsovits_local_api";
  const separationEnabled = usingGptSovits && dubbingEnabled && enableAudioSeparationCheckbox.checked;
  renderProviderVoiceOptions();
  const renderToggles = [renderDubbedCheckbox, renderHardCheckbox, renderSoftCheckbox];
  const dubbingFields = [
    ttsProviderSelect,
    ttsTimingSelect,
    ttsGainInput,
  ];
  const providerVoiceFields = [ttsVoiceSelect];
  const openaiProfileFields = [ttsProfileSelect];
  const localVoicePresetFields = [
    gptSovitsVoicePresetSelect,
    qaQuestionVoicePresetSelect,
    qaAnswerVoicePresetSelect,
  ];
  const gptSovitsFields = [
    gptSovitsApiUrlInput,
    gptSovitsVoicePresetSelect,
    gptSovitsRefAudioPathInput,
    gptSovitsPromptTextInput,
    gptSovitsPromptLangSelect,
    gptSovitsTextLangSelect,
    gptSovitsSpeedFactorInput,
    gptSovitsTextSplitMethodSelect,
  ];
  const dualVoiceVoiceFields = [
    qaQuestionVoiceSelect,
    qaAnswerVoiceSelect,
  ];
  const dualVoiceProfileFields = [
    qaQuestionProfileSelect,
    qaAnswerProfileSelect,
  ];
  const qaBehaviorFields = [qaOverlapStrategySelect];
  const dualVoiceReferenceFields = [
    qaQuestionRefAudioPathInput,
    qaQuestionPromptTextInput,
    qaAnswerRefAudioPathInput,
    qaAnswerPromptTextInput,
  ];
  const localVoiceActionButtons = [
    refreshLocalVoicesBtn,
    saveDefaultLocalVoiceBtn,
    saveQuestionLocalVoiceBtn,
    saveAnswerLocalVoiceBtn,
  ];
  const audioMixFields = [audioMixSelect];
  const separationFields = [
    enableAudioSeparationCheckbox,
    keepSeparatedBgmForMixCheckbox,
    useSeparatedVocalAsReferenceCheckbox,
    separatedBgmVolumeInput,
  ];

  for (const toggle of renderToggles) {
    toggle.disabled = !translationEnabled;
    const label = toggle.closest("label");
    if (label) {
      label.style.opacity = translationEnabled ? "1" : "0.55";
    }
  }

  for (const field of dubbingFields) {
    field.disabled = !dubbingEnabled;
    const label = field.closest("label");
    if (label) {
      label.style.opacity = dubbingEnabled ? "1" : "0.55";
    }
  }

  for (const field of providerVoiceFields) {
    field.disabled = !dubbingEnabled;
    const label = field.closest("label");
    if (label) {
      label.style.opacity = dubbingEnabled ? "1" : "0.55";
    }
  }

  for (const field of openaiProfileFields) {
    field.disabled = !dubbingEnabled || usingGptSovits;
    const label = field.closest("label");
    if (label) {
      label.style.opacity = dubbingEnabled && !usingGptSovits ? "1" : "0.55";
    }
  }

  qaDualVoiceModeSelect.disabled = !dubbingEnabled;
  const dualVoiceModeLabel = qaDualVoiceModeSelect.closest("label");
  if (dualVoiceModeLabel) {
    dualVoiceModeLabel.style.opacity = dubbingEnabled ? "1" : "0.55";
  }

  for (const field of dualVoiceVoiceFields) {
    field.disabled = !dualVoiceEnabled;
    const label = field.closest("label");
    if (label) {
      label.style.opacity = dualVoiceEnabled ? "1" : "0.55";
    }
  }

  for (const field of dualVoiceProfileFields) {
    field.disabled = !dualVoiceEnabled || usingGptSovits;
    const label = field.closest("label");
    if (label) {
      label.style.opacity = dualVoiceEnabled && !usingGptSovits ? "1" : "0.55";
    }
  }

  for (const field of qaBehaviorFields) {
    field.disabled = !dualVoiceEnabled;
    const label = field.closest("label");
    if (label) {
      label.style.opacity = dualVoiceEnabled ? "1" : "0.55";
    }
  }

  for (const field of dualVoiceReferenceFields) {
    field.disabled = !dualVoiceEnabled || !usingGptSovits;
    const label = field.closest("label");
    if (label) {
      label.style.opacity = dualVoiceEnabled && usingGptSovits ? "1" : "0.55";
    }
  }

  for (const field of gptSovitsFields) {
    field.disabled = !dubbingEnabled || !usingGptSovits;
    const label = field.closest("label");
    if (label) {
      label.style.opacity = dubbingEnabled && usingGptSovits ? "1" : "0.55";
    }
  }

  for (const field of localVoicePresetFields) {
    const dualVoiceRoleSelect =
      field === qaQuestionVoicePresetSelect || field === qaAnswerVoicePresetSelect;
    field.disabled = !dubbingEnabled || !usingGptSovits || (dualVoiceRoleSelect && !dualVoiceEnabled);
    const label = field.closest("label");
    if (label) {
      label.style.opacity =
        dubbingEnabled && usingGptSovits && (!dualVoiceRoleSelect || dualVoiceEnabled) ? "1" : "0.55";
    }
  }

  for (const button of localVoiceActionButtons) {
    const role =
      button === saveQuestionLocalVoiceBtn || button === qaQuestionVoicePresetSelect
        ? "question"
        : button === saveAnswerLocalVoiceBtn || button === qaAnswerVoicePresetSelect
          ? "answer"
          : "default";
    const roleNeedsDualVoice = role !== "default";
    button.disabled = !dubbingEnabled || !usingGptSovits || (roleNeedsDualVoice && !dualVoiceEnabled);
    button.style.opacity =
      dubbingEnabled && usingGptSovits && (!roleNeedsDualVoice || dualVoiceEnabled) ? "1" : "0.55";
  }

  if (gptSovitsConfigCard) {
    gptSovitsConfigCard.style.display = usingGptSovits ? "" : "none";
  }
  if (voiceSampleCard) {
    voiceSampleCard.style.display = usingGptSovits ? "none" : "";
  }

  if (dubbingEnabled) {
    audioMixSelect.value = "tts_only";
    originalAudioVolumeInput.value = "0.00";
  } else {
    if (!["keep_original", "mute_original"].includes(audioMixSelect.value)) {
      audioMixSelect.value = "keep_original";
    }
    originalAudioVolumeInput.value = audioMixSelect.value === "mute_original" ? "0.00" : "1.00";
  }

  for (const field of audioMixFields) {
    field.disabled = !translationEnabled || dubbingEnabled;
    const label = field.closest("label");
    if (label) {
      label.style.opacity = !translationEnabled ? "0.55" : dubbingEnabled ? "0.45" : "1";
    }
  }

  originalAudioVolumeInput.disabled = true;
  const originalAudioVolumeLabel = originalAudioVolumeInput.closest("label");
  if (originalAudioVolumeLabel) {
    originalAudioVolumeLabel.style.opacity = "0.45";
  }

  for (const field of separationFields) {
    const isPrimaryToggle = field === enableAudioSeparationCheckbox;
    const needsEnabledSeparation = !isPrimaryToggle;
    field.disabled =
      !dubbingEnabled
      || !usingGptSovits
      || (needsEnabledSeparation && !enableAudioSeparationCheckbox.checked);
    const label = field.closest("label");
    if (label) {
      label.style.opacity =
        dubbingEnabled && usingGptSovits && (!needsEnabledSeparation || enableAudioSeparationCheckbox.checked)
          ? "1"
          : "0.55";
    }
  }

  if (!usingGptSovits) {
    enableAudioSeparationCheckbox.checked = false;
    keepSeparatedBgmForMixCheckbox.checked = false;
    useSeparatedVocalAsReferenceCheckbox.checked = false;
  }

  if (!translationEnabled) {
    dubbingModeHint.textContent = "当前设置为不翻译，流程会停在源字幕提取阶段，方便你先审核中文字幕质量。";
    return;
  }

  if (dubbingEnabled) {
    if (usingGptSovits) {
      dubbingModeHint.textContent = dualVoiceEnabled
        ? separationEnabled
          ? "当前会使用本地 GPT-SoVITS 做双声线配音，并先执行本地人声 / BGM 分离。原视频人声会被去掉；你可以回混分离后的原 BGM，并让提问 / 回答分别使用自动提取的参考音。"
          : "当前会使用本地 GPT-SoVITS 做双声线配音。原视频音轨会被完全静音；提问和回答可以分别走不同参考音，并按你的重叠策略避让。"
        : separationEnabled
          ? "当前会使用本地 GPT-SoVITS 做单声线配音，并先执行本地人声 / BGM 分离。你可以保留分离后的原 BGM，并把分离人声自动当成参考音。"
          : "当前会使用本地 GPT-SoVITS 做单声线配音。原视频音轨会被完全静音；请至少填写默认参考音频路径和默认参考文本。";
    } else {
      dubbingModeHint.textContent = dualVoiceEnabled
        ? "当前只会保留英文配音，原视频音轨会被完全静音。检测到问答型双说话人时，会自动把短提问路由到“提问音色”，把主讲长段路由到“回答音色”，并按你的重叠策略避让。"
        : "当前只会保留英文配音，原视频音轨会被完全静音，不再和英文配音混在一起。觉得声音偏小的话，可以直接把“英文配音音量”继续往上调。";
    }
    } else {
      dubbingModeHint.textContent = "当前不会生成英文配音，只输出英文字幕视频。你可以手动决定“保留原视频音频”还是“静音原视频音频”；程序不会自动把背景音乐判成配音去生成英配。";
    }
  }

function updateVoiceSampleSelectionHint() {
  if (ttsProviderSelect.value !== "openai_speech") {
    voiceSampleInfo.textContent = [
      "当前提供方：本地 GPT-SoVITS",
      "OpenAI 音色试听库当前已隐藏。",
      "请直接从本地音色库选择参考音，或填写参考音频路径和参考文本。",
    ].join("\n");
    return;
  }
  const currentVoice = ttsVoiceSelect.value;
  const sample = voiceSamples.find((item) => item.voice === currentVoice);
  if (sample && sample.available) {
    voiceSampleInfo.textContent = [
      `当前音色：${currentVoice}`,
      "这个音色已经有本地试听缓存。",
      "点击下方列表里的“试听”即可直接播放，不会再次消耗 token。",
    ].join("\n");
  } else {
    voiceSampleInfo.textContent = [
      `当前音色：${currentVoice}`,
      "这个音色还没有本地试听缓存。",
      "先点“生成当前音色试听”，生成一次后，后面网页都会直接播放本地文件。",
    ].join("\n");
  }
}

async function autoFixSingleExtractMode(videoPath) {
  if (subtitleModeSelect.value !== "extract") {
    return;
  }
  if (!lastSingleInspection || lastSingleInspection.video_path !== videoPath) {
    await inspectSingleVideoData(videoPath);
  }
  if (lastSingleInspection && Number(lastSingleInspection.subtitle_stream_count || 0) === 0) {
    subtitleModeSelect.value = "auto";
    setBanner("当前视频没有内嵌文本字幕，已自动改回“自动：先提取，提取不到再转写”。", "warn");
  }
}

function autoFixBatchExtractMode() {
  let adjusted = 0;
  for (const video of batchVideos) {
    if (!video.selected) {
      continue;
    }
    if ((video.overrides?.subtitle_mode || "auto") === "extract" && Number(video.subtitle_stream_count || 0) === 0) {
      video.overrides.subtitle_mode = "auto";
      adjusted += 1;
      if (video.id === activeBatchVideoId) {
        subtitleModeSelect.value = "auto";
      }
    }
  }
  if (adjusted > 0) {
    setBanner(`有 ${adjusted} 个视频没有内嵌文本字幕，已自动改回“自动：先提取，提取不到再转写”。`, "warn");
  }
}

function renderJobCard(job) {
  const stages = Array.isArray(job.stages) ? job.stages : [];
  const artifacts = job.artifacts || {};
  const previewArtifacts = getPreviewArtifacts(job);
  const stageHtml = stages
    .map(
      (stage) => `
        <li class="stage-item ${escapeHtml(stage.status || "pending")}">
          <div class="stage-line">
            <strong>${escapeHtml(stage.label || stage.key || "")}</strong>
            <span>${escapeHtml(stage.status || "pending")}</span>
          </div>
          <p>${escapeHtml(stage.detail || "")}</p>
        </li>
      `,
    )
    .join("");

  const artifactEntries = Object.entries(artifacts);
  const artifactHtml = artifactEntries.length
    ? artifactEntries
        .map(
          ([key, value]) => `
            <div class="artifact-row">
              <div class="artifact-row-head">
                <span>${escapeHtml(key)}</span>
                ${renderArtifactActionButton(job, key, value)}
              </div>
              <code>${escapeHtml(String(value))}</code>
            </div>
          `,
        )
        .join("")
    : '<div class="artifact-empty">当前还没有可展示的中间文件。</div>';

  const previewActionsHtml = previewArtifacts.length
    ? `
      <div class="artifact-actions">
        ${previewArtifacts
          .map(
            (artifact) => `
              <button
                type="button"
                class="artifact-action-btn ${resultPreviewJobId === job.id && resultPreviewArtifactKey === artifact.key ? "active" : ""}"
                data-preview-job="${escapeHtml(job.id || "")}"
                data-preview-artifact="${escapeHtml(artifact.key)}"
              >
                预览${escapeHtml(artifact.label)}
              </button>
            `,
          )
          .join("")}
      </div>
    `
    : "";

  return `
    <article class="job-card ${escapeHtml(job.status || "queued")}">
      <div class="job-card-head">
        <div>
          <h3>${escapeHtml(job.id || "")}</h3>
          <p>${escapeHtml(job.message || "等待运行")}</p>
        </div>
        <div class="job-state">${escapeHtml(job.status || "queued")}</div>
      </div>
      <div class="job-meta">
        <span>当前阶段: ${escapeHtml(job.current_stage || "queued")}</span>
        <span>停止位置: ${escapeHtml(job.stop_after_stage || "complete")}</span>
      </div>
      ${previewActionsHtml}
      <ol class="stage-list">${stageHtml}</ol>
      <div class="artifact-box">
        <strong>中间产物</strong>
        ${artifactHtml}
      </div>
    </article>
  `;
}

function renderInspectionText(inspection) {
  const lines = [];
  lines.push(`文件名：${inspection.file_name || "-"}`);
  lines.push(`路径：${inspection.video_path || "-"}`);
  lines.push(`时长：${formatDuration(inspection.duration_seconds)}`);
  lines.push(`大小：${formatBytes(inspection.size_bytes)}`);
  lines.push(`是否有音轨：${inspection.has_audio ? "有" : "无"}`);
  lines.push(`可提取内嵌字幕流：${inspection.subtitle_stream_count || 0}`);

  const streams = Array.isArray(inspection.subtitle_streams) ? inspection.subtitle_streams : [];
  if (streams.length) {
    lines.push("");
    lines.push("可提取字幕流详情：");
    for (const stream of streams) {
      lines.push(
        `#${stream.index} | ${stream.codec_name} | 语言 ${stream.language || "-"} | 文本字幕 ${stream.text_based ? "是" : "否"}`,
      );
    }
  }

  return lines.join("\n");
}

function renderArtifactActionButton(job, key, value) {
  if (!value || !isPreviewArtifactKey(key)) {
    return "";
  }
  const active = resultPreviewJobId === job.id && resultPreviewArtifactKey === key ? "active" : "";
  return `
    <button
      type="button"
      class="artifact-action-btn ${active}"
      data-preview-job="${escapeHtml(job.id || "")}"
      data-preview-artifact="${escapeHtml(key)}"
    >
      预览
    </button>
  `;
}

function bindPreviewButtons() {
  for (const button of document.querySelectorAll("[data-preview-job][data-preview-artifact]")) {
    button.addEventListener("click", (event) => {
      event.stopPropagation();
      const jobId = button.dataset.previewJob || "";
      const artifactKey = button.dataset.previewArtifact || "";
      selectResultPreview(jobId, artifactKey);
    });
  }
}

function syncResultPreview(jobs) {
  const selectedJob = jobs.find((job) => job.id === resultPreviewJobId);
  if (selectedJob) {
    const selectedPath = selectedJob.artifacts && selectedJob.artifacts[resultPreviewArtifactKey];
    if (selectedPath) {
      renderResultPreview(selectedJob, resultPreviewArtifactKey);
      return;
    }
  }

  const fallback = choosePreviewJob(jobs);
  if (!fallback) {
    clearResultPreview();
    return;
  }

  const preferredArtifact = getPreferredPreviewArtifact(fallback);
  if (!preferredArtifact) {
    clearResultPreview();
    return;
  }
  renderResultPreview(fallback, preferredArtifact.key);
}

function choosePreviewJob(jobs) {
  const ordered = [...jobs].reverse();
  return (
    ordered.find((job) => job.status === "done" && getPreferredPreviewArtifact(job)) ||
    ordered.find((job) => getPreferredPreviewArtifact(job)) ||
    null
  );
}

function getPreviewArtifacts(job) {
  const artifacts = job.artifacts || {};
  const specs = [
    { key: "hard_subtitle_video", label: "硬字幕替换版" },
    { key: "dubbed_video", label: "英文配音版" },
    { key: "soft_subtitle_video", label: "软字幕版" },
  ];
  return specs.filter((item) => Boolean(artifacts[item.key]));
}

function getPreferredPreviewArtifact(job) {
  const previewArtifacts = getPreviewArtifacts(job);
  return previewArtifacts.length ? previewArtifacts[0] : null;
}

function isPreviewArtifactKey(key) {
  return ["hard_subtitle_video", "dubbed_video", "soft_subtitle_video"].includes(String(key || ""));
}

function selectResultPreview(jobId, artifactKey) {
  resultPreviewJobId = jobId;
  resultPreviewArtifactKey = artifactKey;
  const job = latestJobs.find((item) => item.id === jobId);
  if (!job) {
    clearResultPreview();
    return;
  }
  renderResultPreview(job, artifactKey);
  updateJobBoard(latestJobs);
}

function renderResultPreview(job, artifactKey) {
  const artifacts = job.artifacts || {};
  const artifactPath = artifacts[artifactKey];
  if (!artifactPath) {
    clearResultPreview();
    return;
  }

  resultPreviewJobId = job.id;
  resultPreviewArtifactKey = artifactKey;

  const artifactMeta = getPreviewArtifacts(job).find((item) => item.key === artifactKey) || {
    key: artifactKey,
    label: artifactKey,
  };
  const mediaUrl = buildMediaUrl(artifactPath);
  if (resultPreview.src !== `${window.location.origin}${mediaUrl}`) {
    resultPreview.src = mediaUrl;
    resultPreview.load();
  }

  resultPreviewTitle.textContent = `${job.id} | ${artifactMeta.label}`;
  resultPreviewInfo.textContent = [
    `任务：${job.id || "-"}`,
    `状态：${job.status || "-"}`,
    `当前预览：${artifactMeta.label}`,
    `路径：${artifactPath}`,
    "",
    "提示：如果要检查“英文字幕是否真正覆盖原中文”，优先看“硬字幕替换版”。",
  ].join("\n");

  const buttonsHtml = getPreviewArtifacts(job)
    .map(
      (artifact) => `
        <button
          type="button"
          class="artifact-action-btn ${artifact.key === artifactKey ? "active" : ""}"
          data-preview-job="${escapeHtml(job.id || "")}"
          data-preview-artifact="${escapeHtml(artifact.key)}"
        >
          查看${escapeHtml(artifact.label)}
        </button>
      `,
    )
    .join("");
  resultPreviewActions.innerHTML = buttonsHtml || '<div class="artifact-empty">当前还没有可预览的成片。</div>';
  bindPreviewButtons();
}

function clearResultPreview() {
  resultPreviewJobId = "";
  resultPreviewArtifactKey = "";
  resultPreview.removeAttribute("src");
  resultPreview.load();
  resultPreviewTitle.textContent = "最终成片预览";
  resultPreviewInfo.textContent = "任务跑完后，这里会显示可预览的最终视频。优先顺序是：硬字幕替换版、英文配音版、软字幕版。";
  resultPreviewActions.innerHTML = '<div class="artifact-empty">当前还没有可预览的成片。</div>';
}

function buildMediaUrl(filePath) {
  return `/api/media?path=${encodeURIComponent(String(filePath || ""))}`;
}

function playVoiceSample(voice) {
  const sample = voiceSamples.find((item) => item.voice === voice);
  if (!sample || !sample.available) {
    setBanner(`音色 ${voice} 还没有本地试听缓存。`, "warn");
    return;
  }
  activeVoiceSample = voice;
  const mediaUrl = sample.preview_url || buildMediaUrl(sample.path || "");
  if (voiceSamplePlayer.src !== `${window.location.origin}${mediaUrl}`) {
    voiceSamplePlayer.src = mediaUrl;
    voiceSamplePlayer.load();
  }
  voiceSampleTitle.textContent = `${voice} 音色试听`;
  voiceSampleInfo.textContent = [
    `当前试听：${voice}`,
    `描述：${sample.label || "-"}`,
    `缓存路径：${sample.path || "-"}`,
    "",
    "这是本地缓存音频，反复播放不会再次消耗 token。",
  ].join("\n");
  renderVoiceSampleList();
}

/* ---------- 本地音色试听（GPT-SoVITS 参考音预览） ---------- */

function getLocalVoicePreviewBtn(role) {
  if (role === "question") return previewQuestionVoiceBtn;
  if (role === "answer") return previewAnswerVoiceBtn;
  return previewDefaultVoiceBtn;
}

function updateLocalVoicePreviewButtons() {
  for (const role of ["default", "question", "answer"]) {
    const btn = getLocalVoicePreviewBtn(role);
    const presetSelect = getRoleReferenceFields(role).presetSelect;
    const selectedId = presetSelect.value;
    const profile = selectedId ? localVoiceProfiles.find((item) => (item.id || "") === selectedId) : null;
    btn.disabled = !profile || !profile.preview_url;
  }
}

function playLocalVoicePreview(role) {
  const presetSelect = getRoleReferenceFields(role).presetSelect;
  const selectedId = presetSelect.value;
  const profile = selectedId ? localVoiceProfiles.find((item) => (item.id || "") === selectedId) : null;
  if (!profile || !profile.preview_url) {
    setBanner("请先选中一个本地音色，才能试听。", "warn");
    return;
  }
  const mediaUrl = profile.preview_url;
  localVoicePreviewLabel.textContent = `试听：${profile.name || "参考音"}`;
  localVoicePreviewPlayer.src = mediaUrl;
  localVoicePreviewPlayer.load();
  localVoicePreviewBar.style.display = "";
  localVoicePreviewPlayer.play().catch(() => {});
}

function stopLocalVoicePreview() {
  localVoicePreviewPlayer.pause();
  localVoicePreviewPlayer.removeAttribute("src");
  localVoicePreviewBar.style.display = "none";
}

localVoicePreviewPlayer.addEventListener("ended", () => {
  localVoicePreviewBar.style.display = "none";
});

/* ---------- GPT-SoVITS 参考音频自动转写 ---------- */

const transcribeDefaultRefBtn = document.getElementById("transcribeDefaultRefBtn");
const transcribeQuestionRefBtn = document.getElementById("transcribeQuestionRefBtn");
const transcribeAnswerRefBtn = document.getElementById("transcribeAnswerRefBtn");
const batchTranscribeAllVoicesBtn = document.getElementById("batchTranscribeAllVoicesBtn");
const batchTranscribeOverwrite = document.getElementById("batchTranscribeOverwrite");
const batchTranscribeStatus = document.getElementById("batchTranscribeStatus");

async function transcribeReferenceAudio(audioPathInput, promptTextInput, promptLangSelect, btn) {
  const audioPath = audioPathInput.value.trim();
  if (!audioPath) {
    setBanner("请先填写参考音频路径。", "error");
    return;
  }
  const originalText = btn.textContent;
  btn.disabled = true;
  btn.textContent = "转写中…";
  try {
    const data = await request("/api/transcribe_reference", {
      method: "POST",
      body: JSON.stringify({ path: audioPath, auto_save: true }),
    });
    if (data.prompt_text) {
      promptTextInput.value = data.prompt_text;
    }
    if (data.prompt_lang && promptLangSelect) {
      promptLangSelect.value = data.prompt_lang;
    }
    setBanner(`转写完成：${data.prompt_text ? data.prompt_text.substring(0, 80) + "…" : "(无结果)"}`, "success");
    // Refresh voice list in case metadata was updated.
    loadLocalVoiceProfiles();
  } catch (error) {
    setBanner(`转写失败：${error}`, "error");
  } finally {
    btn.disabled = false;
    btn.textContent = originalText;
  }
}

transcribeDefaultRefBtn.addEventListener("click", () => {
  transcribeReferenceAudio(
    gptSovitsRefAudioPathInput,
    document.getElementById("gptSovitsPromptText"),
    document.getElementById("gptSovitsPromptLang"),
    transcribeDefaultRefBtn,
  );
});

transcribeQuestionRefBtn.addEventListener("click", () => {
  transcribeReferenceAudio(
    document.getElementById("qaQuestionRefAudioPath"),
    document.getElementById("qaQuestionPromptText"),
    null,
    transcribeQuestionRefBtn,
  );
});

transcribeAnswerRefBtn.addEventListener("click", () => {
  transcribeReferenceAudio(
    document.getElementById("qaAnswerRefAudioPath"),
    document.getElementById("qaAnswerPromptText"),
    null,
    transcribeAnswerRefBtn,
  );
});

batchTranscribeAllVoicesBtn.addEventListener("click", async () => {
  batchTranscribeAllVoicesBtn.disabled = true;
  batchTranscribeStatus.textContent = "正在批量转写，请稍候…";
  try {
    const data = await request("/api/batch_transcribe_voices", {
      method: "POST",
      body: JSON.stringify({
        overwrite_all: batchTranscribeOverwrite.checked,
      }),
    });
    const results = data.results || [];
    const okCount = results.filter((r) => r.status === "ok").length;
    const skipCount = results.filter((r) => r.status === "skipped").length;
    const failCount = results.filter((r) => r.status === "failed").length;
    batchTranscribeStatus.textContent = `完成：${okCount} 个成功，${skipCount} 个跳过，${failCount} 个失败`;
    setBanner(`批量转写完成：${okCount} 个音色已更新 prompt_text。`, "success");
    loadLocalVoiceProfiles();
  } catch (error) {
    batchTranscribeStatus.textContent = "转写失败";
    setBanner(`批量转写失败：${error}`, "error");
  } finally {
    batchTranscribeAllVoicesBtn.disabled = false;
  }
});

/* ---------- 批量快捷设置面板 音色试听 ---------- */

function getSelectedBatchQuickVoicePreviewUrl() {
  const provider = batchQuickTtsProviderSelect.value;
  if (provider === "gptsovits_local_api") {
    const selectedId = batchQuickTtsVoiceSelect.value;
    const profile = selectedId ? localVoiceProfiles.find((item) => (item.id || "") === selectedId) : null;
    if (profile && profile.preview_url) {
      return { url: profile.preview_url, name: profile.name || "本地音色" };
    }
    return null;
  }
  // OpenAI voice
  const voice = batchQuickTtsVoiceSelect.value;
  if (!voice) return null;
  const sample = voiceSamples.find((item) => item.voice === voice);
  if (sample && sample.available) {
    const mediaUrl = sample.preview_url || buildMediaUrl(sample.path || "");
    return { url: mediaUrl, name: voice };
  }
  return null;
}

function updateBatchQuickVoicePreviewState() {
  const info = getSelectedBatchQuickVoicePreviewUrl();
  batchQuickVoicePreviewBar.style.display = info ? "" : "none";
  batchQuickPreviewPlayBtn.disabled = !info;
  if (info) {
    batchQuickPreviewLabel.textContent = `试听：${info.name}`;
  }
}

function playBatchQuickVoicePreview() {
  const info = getSelectedBatchQuickVoicePreviewUrl();
  if (!info) {
    setBanner("当前选中的音色没有可试听的音频。", "warn");
    return;
  }
  batchQuickPreviewPlayer.src = info.url;
  batchQuickPreviewPlayer.load();
  batchQuickPreviewPlayer.play().catch(() => {});
  batchQuickPreviewStopBtn.style.display = "";
  batchQuickPreviewLabel.textContent = `正在试听：${info.name}`;
}

function stopBatchQuickVoicePreview() {
  batchQuickPreviewPlayer.pause();
  batchQuickPreviewPlayer.removeAttribute("src");
  batchQuickPreviewStopBtn.style.display = "none";
  updateBatchQuickVoicePreviewState();
}

batchQuickPreviewPlayer.addEventListener("ended", () => {
  batchQuickPreviewStopBtn.style.display = "none";
  updateBatchQuickVoicePreviewState();
});

function setBanner(message, kind) {
  resultBanner.textContent = message;
  resultBanner.className = `result-banner ${kind}`;
}

function getSettingsElements() {
  return [
    subtitleModeSelect,
    translateEnabledCheckbox,
    translateModeSelect,
    translateBatchSizeInput,
    stopAfterStageSelect,
    processingPresetSelect,
    sourceLangSelect,
    targetLangSelect,
    maskModeSelect,
    maskBottomRatioInput,
    overlaySubtitlesCheckbox,
    overwriteCheckbox,
    ttsProviderSelect,
    ttsVoiceSelect,
    ttsProfileSelect,
    ttsTimingSelect,
    ttsGainInput,
    gptSovitsApiUrlInput,
    gptSovitsRefAudioPathInput,
    gptSovitsPromptTextInput,
    gptSovitsPromptLangSelect,
    gptSovitsTextLangSelect,
    gptSovitsSpeedFactorInput,
    gptSovitsTextSplitMethodSelect,
    qaDualVoiceModeSelect,
    qaQuestionVoiceSelect,
    qaQuestionProfileSelect,
    qaAnswerVoiceSelect,
    qaAnswerProfileSelect,
    qaQuestionRefAudioPathInput,
    qaQuestionPromptTextInput,
    qaAnswerRefAudioPathInput,
    qaAnswerPromptTextInput,
    qaOverlapStrategySelect,
    audioMixSelect,
    originalAudioVolumeInput,
    enableAudioSeparationCheckbox,
    keepSeparatedBgmForMixCheckbox,
    useSeparatedVocalAsReferenceCheckbox,
    separatedBgmVolumeInput,
    externalVoicePlatformSelect,
    externalVoiceNameInput,
    externalVoiceIdInput,
    externalVoiceNoteInput,
    autoSkipMusicOnlyCheckbox,
    musicSkipCopyRootInput,
    musicSkipRelativeToInput,
    musicSkipSubfolderNameInput,
    renderDubbedCheckbox,
    renderHardCheckbox,
    renderSoftCheckbox,
  ];
}

function structuredCloneSafe(value) {
  return JSON.parse(JSON.stringify(value));
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function normalizePositiveInteger(value, fallbackValue) {
  const parsed = Number(value);
  if (!Number.isFinite(parsed) || parsed < 1) {
    return fallbackValue;
  }
  return Math.floor(parsed);
}

function normalizeBoundedFloat(value, fallbackValue, minValue, maxValue) {
  const parsed = Number(value);
  if (!Number.isFinite(parsed)) {
    return fallbackValue;
  }
  return Math.min(Math.max(parsed, minValue), maxValue);
}

function resolveClientAudioMixMode() {
  if (translateEnabledCheckbox.checked && renderDubbedCheckbox.checked) {
    if (
      ttsProviderSelect.value === "gptsovits_local_api"
      && enableAudioSeparationCheckbox.checked
      && keepSeparatedBgmForMixCheckbox.checked
    ) {
      return "tts_with_separated_bgm";
    }
    return "tts_only";
  }
  return audioMixSelect.value;
}

function isSingleMode() {
  return processingModeSelect.value === "single_review";
}

function slugifyClient(value) {
  return String(value || "")
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "") || "video";
}

function stripExtension(fileName) {
  const name = String(fileName || "");
  const index = name.lastIndexOf(".");
  return index > 0 ? name.slice(0, index) : name;
}

function getFileName(filePath) {
  const normalized = String(filePath || "").replaceAll("/", "\\");
  const parts = normalized.split("\\");
  return parts[parts.length - 1] || normalized;
}

function formatBytes(value) {
  const bytes = Number(value || 0);
  if (!Number.isFinite(bytes) || bytes <= 0) {
    return "0 B";
  }
  const units = ["B", "KB", "MB", "GB"];
  let size = bytes;
  let unitIndex = 0;
  while (size >= 1024 && unitIndex < units.length - 1) {
    size /= 1024;
    unitIndex += 1;
  }
  return `${size.toFixed(size >= 10 || unitIndex === 0 ? 0 : 1)} ${units[unitIndex]}`;
}

function formatDuration(value) {
  const seconds = Number(value || 0);
  if (!Number.isFinite(seconds) || seconds <= 0) {
    return "-";
  }
  const totalSeconds = Math.round(seconds);
  const mins = Math.floor(totalSeconds / 60);
  const secs = totalSeconds % 60;
  return `${mins}:${String(secs).padStart(2, "0")}`;
}

function updateBatchOutputPreview() {
  if (!batchOutputPreview) {
    return;
  }

  if (!batchVideos.length) {
    batchOutputPreview.innerHTML = '<div class="empty-state">扫描并勾选批量视频后，这里会预览已处理视频路径、未处理视频复制路径和工作目录。</div>';
    return;
  }

  const outputRoot = normalizeWindowsPath(outputRootInput.value.trim());
  const processedRoot = getProcessedOutputRoot();
  const skippedRoot = getSkippedOutputRoot();
  const selectedVideos = batchVideos.filter((item) => item.selected);
  const unselectedVideos = batchVideos.filter((item) => !item.selected);

  const activeVideo = batchVideos.find((item) => item.id === activeBatchVideoId) || batchVideos[0];
  const activePreview = activeVideo ? buildBatchOutputPreviewModel(activeVideo) : null;
  const hardEnabledCount = selectedVideos.filter((item) => isHardSubtitleEnabled(item.overrides || {})).length;
  const sampleVideos = selectedVideos.slice(0, 5);
  const sampleHtml = sampleVideos
    .map((video) => renderBatchOutputPreviewRow(buildBatchOutputPreviewModel(video), video.file_name || video.id))
    .join("");
  const skippedSampleVideos = unselectedVideos.slice(0, 5);
  const skippedSampleHtml = skippedSampleVideos
    .map((video) => renderBatchSkipPreviewRow(video, video.file_name || video.id))
    .join("");
  const remaining = Math.max(selectedVideos.length - sampleVideos.length, 0);
  const skippedRemaining = Math.max(unselectedVideos.length - skippedSampleVideos.length, 0);
  const activeFinalText = activePreview
    ? activeVideo && !activeVideo.selected
      ? activePreview.skippedPath
      : activePreview.hardOutputEnabled
        ? activePreview.finalPath
        : "当前这条视频未开启“硬字幕 MP4”，所以不会写入已处理成品目录。"
    : "-";
  const activeLabel = activeVideo
    ? activeVideo.selected
      ? `当前选中视频：${activeVideo.file_name || activeVideo.id}`
      : `当前选中视频（未勾选，会复制到未处理目录）：${activeVideo.file_name || activeVideo.id}`
    : "当前选中视频";

  batchOutputPreview.innerHTML = `
    <div class="output-preview-summary">
      <span class="batch-video-tag process">进入已处理视频 ${selectedVideos.length} 条</span>
      <span class="batch-video-tag skip">进入未处理视频 ${unselectedVideos.length} 条</span>
      <span class="batch-video-tag">预计输出硬字幕成片 ${hardEnabledCount} 条</span>
      <span class="batch-video-tag">输出根目录 ${escapeHtml(outputRoot || "未填写")}</span>
    </div>
    <div class="output-preview-grid">
      <div class="artifact-row">
        <div class="artifact-row-head">
          <span>已处理视频目录</span>
        </div>
        <code>${escapeHtml(processedRoot || "未填写")}</code>
      </div>
      <div class="artifact-row">
        <div class="artifact-row-head">
          <span>未处理视频目录</span>
        </div>
        <code>${escapeHtml(skippedRoot || "未填写")}</code>
      </div>
    </div>
    ${
      activePreview
        ? `
          <div class="output-preview-grid">
            <div class="artifact-row">
              <div class="artifact-row-head">
                <span>${escapeHtml(activeLabel)}的目标路径</span>
              </div>
              <code>${escapeHtml(activeFinalText)}</code>
            </div>
            <div class="artifact-row">
              <div class="artifact-row-head">
                <span>这条视频的工作目录</span>
              </div>
              <code>${escapeHtml(activePreview.workDir || "未处理视频不会生成工作目录")}</code>
            </div>
          </div>
        `
        : ""
    }
    <div class="output-preview-paths">
      <strong>已处理视频示例</strong>
      ${sampleHtml || '<div class="artifact-empty">当前没有勾选任何视频进入处理目录。</div>'}
      ${
        remaining > 0
          ? `<div class="artifact-empty">另外还有 ${remaining} 条视频会按同样的目录镜像规则输出。</div>`
          : ""
      }
    </div>
    <div class="output-preview-paths">
      <strong>未处理视频示例</strong>
      ${skippedSampleHtml || '<div class="artifact-empty">当前没有未勾选视频。</div>'}
      ${
        skippedRemaining > 0
          ? `<div class="artifact-empty">另外还有 ${skippedRemaining} 条视频会直接复制到未处理目录。</div>`
          : ""
      }
    </div>
    <p class="helper-copy compact-helper">中间字幕、配音、日志会写进“已处理视频”目录下的 <code>_jobs</code> 工作目录；未处理视频只做路径镜像复制，不会进入处理流水线。</p>
  `;
}

function updateSingleOutputPreview() {
  if (!singleOutputPreview) {
    return;
  }

  const referencePath =
    uploadedVideoPathInput.value.trim() ||
    (singleVideoFileInput.files && singleVideoFileInput.files[0] ? singleVideoFileInput.files[0].name : "");
  if (!referencePath) {
    singleOutputPreview.innerHTML = '<div class="empty-state">先选择或上传一个样片，这里才会显示最终成片路径预览。</div>';
    return;
  }

  const preview = buildSingleOutputPreviewModel(referencePath);
  const overrides = collectFormOverrides();
  const hardOutputEnabled = isHardSubtitleEnabled(overrides);
  const finalText = hardOutputEnabled
    ? preview.finalPath
    : "当前未开启“硬字幕 MP4”，所以自定义成品目录里不会写入最终成片。";
  const sourceHint = uploadedVideoPathInput.value.trim()
    ? "当前会按审核区里的实际文件名输出最终成片。"
    : "如果还没上传，当前先按本地文件名预估；上传后会以审核区里的实际文件名为准。";

  singleOutputPreview.innerHTML = `
    <div class="output-preview-summary">
      <span class="batch-video-tag">成品目录 ${escapeHtml(preview.outputRoot || "未填写")}</span>
      <span class="batch-video-tag">${hardOutputEnabled ? "会输出硬字幕成片" : "当前不会输出硬字幕成片"}</span>
    </div>
    <div class="output-preview-grid">
      <div class="artifact-row">
        <div class="artifact-row-head">
          <span>最终硬字幕成片路径</span>
        </div>
        <code>${escapeHtml(finalText)}</code>
      </div>
      <div class="artifact-row">
        <div class="artifact-row-head">
          <span>工作目录</span>
        </div>
        <code>${escapeHtml(preview.workDir)}</code>
      </div>
      <div class="artifact-row">
        <div class="artifact-row-head">
          <span>Manifest 路径</span>
        </div>
        <code>${escapeHtml(singleManifestPathInput.value.trim() || "-")}</code>
      </div>
    </div>
    <p class="helper-copy compact-helper">${escapeHtml(sourceHint)}</p>
  `;
}

function renderBatchOutputPreviewRow(preview, label) {
  const finalText = preview.hardOutputEnabled
    ? preview.finalPath
    : "当前未开启“硬字幕 MP4”，这条视频不会写入已处理成品目录。";
  return `
    <div class="artifact-row">
      <div class="artifact-row-head">
        <span>${escapeHtml(label)}</span>
      </div>
      <code>${escapeHtml(finalText)}</code>
    </div>
  `;
}

function renderBatchSkipPreviewRow(video, label) {
  const preview = buildBatchOutputPreviewModel(video);
  return `
    <div class="artifact-row">
      <div class="artifact-row-head">
        <span>${escapeHtml(label)}</span>
      </div>
      <code>${escapeHtml(preview.skippedPath)}</code>
    </div>
  `;
}

function buildBatchOutputPreviewModel(video) {
  const processedRoot = getProcessedOutputRoot();
  const skippedRoot = getSkippedOutputRoot();
  const fileName = video.file_name || getFileName(video.video_path || video.relative_path || video.id);
  const relativeParent = getBatchVideoRelativeParent(video);
  const finalDir = joinWindowsPath(processedRoot, relativeParent);
  const jobFolder = video.id || slugifyClient(stripExtension(fileName));
  const workDir = video.selected ? joinWindowsPath(processedRoot, "_jobs", relativeParent, jobFolder) : "";
  const hardOutputEnabled = isHardSubtitleEnabled(video.overrides || {});
  return {
    finalPath: hardOutputEnabled ? joinWindowsPath(finalDir, fileName) : "",
    skippedPath: joinWindowsPath(skippedRoot, relativeParent, fileName),
    workDir,
    hardOutputEnabled,
  };
}

function buildSingleOutputPreviewModel(referencePath) {
  const outputRoot = normalizeWindowsPath(singleOutputRootInput.value.trim());
  const fileName = getFileName(referencePath || "review_video.mp4");
  const stem = stripExtension(fileName || "review_video");
  const jobFolder = slugifyClient(stem || "review_video");
  return {
    outputRoot,
    finalPath: joinWindowsPath(outputRoot, fileName),
    workDir: joinWindowsPath(outputRoot, "_jobs", jobFolder),
  };
}

function getBatchVideoRelativeParent(video) {
  const relativePath = normalizeWindowsPath(video.relative_path || "");
  if (relativePath) {
    return getRelativeParentFromPath(relativePath);
  }

  const inputDir = normalizeWindowsPath(inputDirInput.value.trim());
  const videoPath = normalizeWindowsPath(video.video_path || "");
  if (!inputDir || !videoPath) {
    return "";
  }

  const inputPrefix = trimTrailingSlashes(inputDir).toLowerCase();
  const normalizedVideoPath = trimTrailingSlashes(videoPath);
  if (!normalizedVideoPath.toLowerCase().startsWith(inputPrefix)) {
    return "";
  }
  const relative = normalizedVideoPath.slice(inputPrefix.length).replace(/^\\+/, "");
  return getRelativeParentFromPath(relative);
}

function getProcessedOutputRoot() {
  const outputRoot = normalizeWindowsPath(outputRootInput.value.trim());
  const subfolder = normalizeWindowsPath(processedOutputSubfolderInput.value.trim() || "已处理视频");
  return joinWindowsPath(outputRoot, subfolder);
}

function getSkippedOutputRoot() {
  const explicitRoot = normalizeWindowsPath(musicSkipCopyRootInput.value.trim());
  const rootBase = explicitRoot || normalizeWindowsPath(outputRootInput.value.trim());
  const subfolder = normalizeWindowsPath(skippedOutputSubfolderInput.value.trim() || "未处理视频");
  return joinWindowsPath(rootBase, subfolder);
}

function getRelativeParentFromPath(path) {
  const normalized = normalizeWindowsPath(path).replace(/^\\+/, "").replace(/\\+$/, "");
  if (!normalized) {
    return "";
  }
  const parts = normalized.split("\\").filter(Boolean);
  if (parts.length <= 1) {
    return "";
  }
  parts.pop();
  return parts.join("\\");
}

function isHardSubtitleEnabled(overrides) {
  return Boolean(overrides && overrides.render_hard_subtitle_video);
}

function normalizeWindowsPath(value) {
  let text = String(value || "").trim();
  if (!text) {
    return "";
  }
  if (/^file:\/\//i.test(text)) {
    text = decodeFileUrlToWindowsPath(text);
  }
  return text.replaceAll("/", "\\");
}

function decodeFileUrlToWindowsPath(value) {
  const raw = String(value || "").trim();
  if (!raw) {
    return "";
  }
  try {
    const withoutScheme = raw.replace(/^file:\/\//i, "");
    const decoded = decodeURIComponent(withoutScheme).replaceAll("/", "\\");
    if (/^[A-Za-z]:\\/.test(decoded)) {
      return decoded;
    }
    return `\\\\${decoded.replace(/^\\+/, "")}`;
  } catch (_error) {
    return raw;
  }
}

function joinWindowsPath(...parts) {
  const filtered = parts
    .map((part) => normalizeWindowsPath(part))
    .map((part, index) => (index === 0 ? trimTrailingSlashes(part) : part.replace(/^\\+|\\+$/g, "")))
    .filter(Boolean);

  if (!filtered.length) {
    return "";
  }

  let joined = filtered[0];
  for (let index = 1; index < filtered.length; index += 1) {
    joined = `${trimTrailingSlashes(joined)}\\${filtered[index]}`;
  }
  return joined;
}

function trimTrailingSlashes(value) {
  return String(value || "").replace(/[\\\/]+$/, "");
}

async function request(url, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  const response = await fetch(url, {
    ...options,
    headers,
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "请求失败");
  }
  return data;
}
