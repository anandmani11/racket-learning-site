<script lang="ts">
    import { onMount } from "svelte";

    let editorTextarea: HTMLTextAreaElement;
    type ConsoleItem = { type: "text" | "image"; value: string };
    let consoleItems = $state<ConsoleItem[]>([]);
    let consoleTests = $state<string[]>([]);
    let consoleErrors = $state<string[]>([]);
    let workspaceEl: HTMLDivElement;
    let editor: any;

    let showOutput = $state(false);
    let outputImage = $state<string | null>(null);

    let editorWidthPct = $state(50);
    let isDragging = $state(false);

    let animationRunning = $state(false);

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

        editor.setSize("100%", "100%");
    });

    function refreshEditors() {
        setTimeout(() => {
            editor?.refresh();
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
