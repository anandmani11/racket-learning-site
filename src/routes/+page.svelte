<script lang="ts">
    import { onMount } from "svelte";

    let editorTextarea: HTMLTextAreaElement;
    let editor: any;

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
    });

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
        const [evalOutputs, testOutputs] = result;

        console.log("Outputs:", evalOutputs);
        console.log("Tests:", testOutputs);
    }
</script>

<svelte:head>
    <title>Racket Learning</title>
</svelte:head>

<h1 class="head">Write Something Intellectual:</h1>
<button id="run" onclick={handleRun}>Run</button>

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

<svelte:element this="script" type="py" src="./main.py" config="./pyscript.toml"
></svelte:element>

<style>
    :global(body) {
        margin: 0;
        padding: 20px;
        background-color: #181818;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
            sans-serif;
    }

    .head {
        color: #cccccc;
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
