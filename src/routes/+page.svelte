<script lang="ts">
    import { onMount } from "svelte";

    let editorTextarea: HTMLTextAreaElement;
    type ConsoleItem = { type: "text" | "image"; value: string };
    let consoleItems = $state<ConsoleItem[]>([]);
    let consoleTests = $state<string[]>([]);
    let consoleErrors = $state<string[]>([]);
    let workspaceEl: HTMLDivElement;
    let editor: any;
    let output: any;

    let showOutput = $state(false);
    let outputImage = $state<string | null>(null);

    let editorWidthPct = $state(50);
    let isDragging = $state(false);

    let animationRunning = $state(true);

    onMount(() => {
        const CodeMirror = (window as any).CodeMirror;
        if (!CodeMirror || !editorTextarea) return;

        editor = CodeMirror.fromTextArea(editorTextarea, {
            mode: "scheme",
            lineNumbers: true,
            matchBrackets: true,
            autoCloseBrackets: true,
            indentUnit: 2,
            tabSize: 2,
        });

        editor.setSize("100%", "100%");
    });

    function refreshEditors() {
        setTimeout(() => {
            editor?.refresh();
            if (showOutput) output?.refresh();
        }, 0);
    }

    function toggleOutput() {
        showOutput = !showOutput;
        refreshEditors();
    }

    function startDrag(e: MouseEvent) {
        e.preventDefault();
        isDragging = true;
    }

    function onMouseMove(e: MouseEvent) {
        if (!isDragging || !workspaceEl) return;

        const rect = workspaceEl.getBoundingClientRect();
        const offsetX = e.clientX - rect.left;
        const newPct = (offsetX / rect.width) * 100;

        // clamp between 15%, 85%
        editorWidthPct = Math.min(85, Math.max(15, newPct));
        editor?.refresh();
        output?.refresh();
    }

    function stopDrag() {
        if (isDragging) {
            isDragging = false;
            refreshEditors();
        }
    }

    function handleRun() {
        if (!editor) return;
        const code = editor.getValue();
        const run_code = (window as any).run_code;

        if (!run_code) {
            console.log(
                "Python is still loading—wait a second and click Run again.",
            );
            return;
        }

        const result = run_code(code).toJs({
            dict_converter: Object.fromEntries,
        });
        const [
            evalOutputs = [],
            testOutputs = [],
            errors = [],
            imageResult = null,
            isAnimRunning = false,
        ] = result;

        consoleItems = evalOutputs;
        consoleTests = testOutputs;
        consoleErrors = errors;
        outputImage = imageResult || null;
        animationRunning = Boolean(isAnimRunning);
        showOutput = true;

        refreshEditors();
    }
</script>

<svelte:window onmousemove={onMouseMove} onmouseup={stopDrag} />

<svelte:head>
    <title>Racket Learning</title>
</svelte:head>

<h1 class="head">Write Something Intellectual:</h1>

<div class="controls">
    <button id="run" onclick={handleRun}>Run</button>
    <button id="closeOutput" onclick={toggleOutput}>
        {showOutput ? "X" : "[]"}
    </button>
</div>

<div class="workspace" class:dragging={isDragging} bind:this={workspaceEl}>
    <div
        class="editor-pane"
        style:flex={showOutput ? `0 0 ${editorWidthPct}%` : "1 1 100%"}
    >
        <textarea bind:this={editorTextarea} id="racket-editor">
(define (factorial n)
  (cond
    [(= n 0) 1]
    [else (* n (factorial (- n 1)))]))
(check-expect (factorial 0) 1)
(check-expect (factorial 5) 120)

(factorial 3)
(factorial 12)
        </textarea>
    </div>

    {#if showOutput}
        <!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
        <div
            class="resizer"
            role="separator"
            aria-orientation="vertical"
            onmousedown={startDrag}
        ></div>
    {/if}

    <div class="right-pane" class:hidden={!showOutput}>
        {#if animationRunning}
            <div class="image-pane">
                {#if outputImage}
                    <img src={outputImage} alt="Racket Graphic Output" />
                {:else}
                    <span class="placeholder">Image Output</span>
                {/if}
            </div>
        {/if}

        <div class="console-pane">
            {#if consoleErrors.length > 0}
                {#each consoleErrors as err}
                    <pre class="console-error">{err}</pre>
                {/each}
            {:else}
                {#each consoleTests as test}
                    <pre class="console-line">{test}</pre>
                {/each}
                {#each consoleItems as item}
                    {#if item.type === "image"}
                        <div class="console-image">
                            <img src={item.value} alt="Racket Graphic Output" />
                        </div>
                    {:else}
                        <pre class="console-line">&gt; {item.value}</pre>
                    {/if}
                {/each}
            {/if}
        </div>
    </div>
</div>

<svelte:element this="script" type="py" src="./main.py" config="./pyscript.toml"
></svelte:element>

<style>
    :global(body) {
        margin: 0;
        padding: 20px;
        background-color: #181818;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
            sans-serif;
        width: 100%;
        box-sizing: border-box;
    }

    .head {
        color: #cccccc;
        margin-top: 0;
    }

    .controls {
        display: flex;
        gap: 1rem;
        align-items: center;
        margin-bottom: 1rem;
    }

    .workspace {
        display: flex;
        height: 80vh;
        width: 100%;
    }

    .workspace.dragging {
        user-select: none;
        cursor: col-resize;
    }

    .editor-pane {
        min-width: 0;
        height: 100%;
    }

    .resizer {
        width: 10px;
        margin: 0 3px;
        cursor: col-resize;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }

    .resizer::after {
        content: "";
        width: 2px;
        height: 36px;
        background-color: #3c3c3c;
        border-radius: 2px;
        transition:
            background-color 0.15s,
            height 0.15s;
    }

    .resizer:hover::after,
    .workspace.dragging .resizer::after {
        background-color: #569cd6;
        height: 100%;
    }

    .right-pane {
        flex: 1;
        min-width: 0;
        height: 100%;
        display: flex;
        flex-direction: column;
        gap: 1rem;
    }

    .right-pane.hidden {
        display: none;
    }

    /* top right window */
    .image-pane {
        flex: 1;
        min-height: 0;
        background-color: #1f1f1f;
        border: 1px solid #2b2b2b;
        display: flex;
        align-items: center;
        justify-content: center;
        overflow: auto;
        color: #6e7681;
    }

    .image-pane img {
        max-width: 100%;
        max-height: 100%;
        object-fit: contain;
    }

    /* bottom right window */
    .console-pane {
        flex: 1;
        min-height: 0;
        background-color: #1f1f1f;
        border: 1px solid #2b2b2b;
        padding: 12px;
        overflow-y: auto;
        font-family: Menlo, Monaco, Consolas, "Courier New", monospace;
        font-size: 15px;
        color: #cccccc;
    }

    .console-line,
    .console-error {
        margin: 0 0 6px 0;
        white-space: pre-wrap;
    }

    .console-error {
        color: #f48771;
    }

    .console-image {
        margin: 8px 0;
    }

    :global(.CodeMirror) {
        height: 100% !important;
        border: 1px solid #2b2b2b;
        background-color: #1f1f1f !important;
        color: #cccccc !important;
        font-family: Menlo, Monaco, Consolas, "Courier New", monospace;
        font-size: 15px;
        line-height: 1.5;
    }

    :global(.CodeMirror-gutters) {
        background-color: #1f1f1f !important;
        border-right: none !important;
        padding-right: 8px;
    }

    :global(.CodeMirror-linenumber) {
        color: #6e7681 !important;
    }

    :global(.CodeMirror-cursor) {
        border-left: 1.5px solid #aeafad !important;
    }

    :global(.CodeMirror-selected) {
        background-color: #264f78 !important;
    }

    :global(.cm-comment) {
        color: #6a9955 !important;
    }

    :global(.cm-keyword) {
        color: #569cd6 !important;
    }

    :global(.cm-builtin) {
        color: #569cd6 !important;
    }

    :global(.cm-def) {
        color: #dcdcaa !important;
    }

    :global(.cm-variable) {
        color: #9cdcfe !important;
    }

    :global(.cm-number) {
        color: #b5cea8 !important;
    }

    :global(.cm-string) {
        color: #ce9178 !important;
    }

    :global(.cm-atom) {
        color: #569cd6 !important;
    }

    :global(.cm-bracket-0) {
        color: #ffd700 !important;
    }

    :global(.cm-bracket-1) {
        color: #da70d6 !important;
    }

    :global(.cm-bracket-2) {
        color: #179fff !important;
    }

    :global(.CodeMirror-matchingbracket) {
        background-color: rgba(255, 215, 0, 0.15) !important;
        outline: 1px solid #888888;
        font-weight: bold;
    }
</style>
