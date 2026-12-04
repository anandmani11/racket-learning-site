<script lang="ts">
    import { error } from "@sveltejs/kit";
    import { onMount } from "svelte";

    let editorTextarea: HTMLTextAreaElement;
    let run: HTMLButtonElement;
    let closeOutput: HTMLButtonElement;
    let editor: any;
    let outputTextArea: HTMLTextAreaElement;
    let output: any;

    let showOutput = $state(false);

    onMount(() => {
        const CodeMirror = (window as any).CodeMirror;

        editor = CodeMirror.fromTextArea(editorTextarea, {
            mode: "scheme",
            lineNumbers: true,
            matchBrackets: true,
            autoCloseBrackets: true,
            indentUnit: 2,
            tabSize: 2,
        });

        output = CodeMirror.fromTextArea(outputTextArea, {
            mode: "scheme",
            lineNumbers: true,
            lineNumberFormatter: () => ">",
            matchBrackets: true,
            autoCloseBrackets: true,
            indentUnit: 2,
            tabSize: 2,
            readOnly: "nocursor",
        });

        adjustWindowSize();
    });

    let outputTextTest = ``;
    let outputTextOutput = ``;
    let outputTextErrors = ``;

    function adjustWindowSize() {
        if (!editor || !output) return;

        const outputWrapper = output.getWrapperElement();

        if (showOutput) {
            closeOutput.textContent = "X";
            outputWrapper.style.display = "block";
            editor.setSize("50%", "80vh");
            output.setSize("50%", "80vh");
            output.refresh();
        } else {
            closeOutput.textContent = "[]";
            outputWrapper.style.display = "none";
            editor.setSize("100%", "80vh");
        }
        editor.refresh();
    }

    function toggleOutput() {
        showOutput = !showOutput;
        adjustWindowSize();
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

        const result = run_code(code).toJs();
        const [evalOutputs, testOutputs, errors] = result;

        outputTextTest = ``;
        outputTextOutput = `\nOutputs:\n`;
        outputTextErrors = ``;

        if (errors.length > 0) {
            for (const error of errors) {
                outputTextErrors = outputTextErrors + `${error}\n\n`;
            }
            output.setValue(outputTextErrors);
        } else {
            for (const test of testOutputs) {
                outputTextTest = outputTextTest + `${test}\n`;
            }

            for (const output of evalOutputs) {
                outputTextOutput = outputTextOutput + `\n${output}`;
            }

            output.setValue(outputTextTest + outputTextOutput);
        }

        showOutput = true;
        adjustWindowSize();
    }
</script>

<svelte:head>
    <title>Racket Learning</title>
</svelte:head>

<h1 class="head">Write Something Intellectual:</h1>
<div class="controls">
    <button bind:this={run} id="run" onclick={handleRun}>Run</button>
    <button bind:this={closeOutput} id="closeOutput" onclick={toggleOutput}>
        X
    </button>
</div>
<div class="text">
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
    <textarea readonly bind:this={outputTextArea}></textarea>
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
    }

    .text {
        display: flex;
        gap: 1rem;
        align-items: center;
    }

    .controls {
        display: flex;
        gap: 1rem;
        align-items: center;
    }

    :global(.CodeMirror) {
        height: 80vh;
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

    /* define, lambda, cond */
    :global(.cm-builtin) {
        color: #569cd6 !important;
    }

    /* +, *, - */
    :global(.cm-def) {
        color: #dcdcaa !important;
    }

    /* function names */
    :global(.cm-variable) {
        color: #9cdcfe !important;
    }

    /* parameters & variables */
    :global(.cm-number) {
        color: #b5cea8 !important;
    }

    /* 100, 106.25, 0 */
    :global(.cm-string) {
        color: #ce9178 !important;
    }

    /* "strings" */
    :global(.cm-atom) {
        color: #569cd6 !important;
    }

    /* #t, #f */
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
