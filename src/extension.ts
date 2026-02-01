// The module 'vscode' contains the VS Code extensibility API
// Import the module and reference it with the alias vscode in your code below
import * as vscode from 'vscode';
import * as childProcess from 'child_process';
import * as path from 'path';
import * as fs from 'fs';

// This method is called when your extension is activated
// Your extension is activated the very first time the command is executed
export function activate(context: vscode.ExtensionContext) {

	// Use the console to output diagnostic information (console.log) and errors (console.error)
	// This line of code will only be executed once when your extension is activated
	console.log('Congratulations, your extension "researchTool-011-python-latexdiffFormulaFix" is now active!');

	// The command has been defined in the package.json file
	// Now provide the implementation of the command with registerCommand
	// The commandId parameter must match the command field in package.json
	const disposable = vscode.commands.registerCommand('researchTool-011-python-latexdiffFormulaFix.helloWorld', () => {
		// The code you place here will be executed every time your command is executed
		// Display a message box to the user
		vscode.window.showInformationMessage('Hello World from 011 latexdiff 公式修复!');
	});

	// Register the fixLatexdiffFormula command
	const fixDisposable = vscode.commands.registerCommand('researchTool-011-python-latexdiffFormulaFix.fixLatexdiffFormula', async () => {
		// Get the active text editor
		const editor = vscode.window.activeTextEditor;
		if (!editor) {
			vscode.window.showErrorMessage('No active text editor found. Please open a file first.');
			return;
		}

		const document = editor.document;
		const filePath = document.uri.fsPath;

		// Check if the file is a .tex file
		if (!filePath.endsWith('.tex')) {
			vscode.window.showWarningMessage('This command is intended for .tex files. Do you want to continue anyway?');
			// Continue processing regardless of file extension
		}

		try {
			// Get the file content
			const content = document.getText();

			// Path to the Python script
			const pythonScriptPath = path.join(context.extensionPath, 'src', 'fix_latexdiff.py');

			// Check if the Python script exists
			if (!fs.existsSync(pythonScriptPath)) {
				vscode.window.showErrorMessage(`Python script not found: ${pythonScriptPath}`);
				return;
			}

			// Create a temporary file to pass to the Python script
			const tempInputFile = path.join(path.dirname(filePath), `temp_${path.basename(filePath)}`);
			const tempOutputFile = path.join(path.dirname(filePath), `temp_output_${path.basename(filePath)}`);

			// Write the content to the temporary input file
			fs.writeFileSync(tempInputFile, content, { encoding: 'utf-8' });

			// Execute the Python script
			const pythonPath = 'python'; // Use 'python' on Windows
			const result = await executePythonScript(pythonPath, [pythonScriptPath, tempInputFile, tempOutputFile]);

			if (result.success) {
				// Read the processed content
				const processedContent = fs.readFileSync(tempOutputFile, { encoding: 'utf-8' });

				// Replace the document content
				await editor.edit(editBuilder => {
					const start = new vscode.Position(0, 0);
					const end = new vscode.Position(document.lineCount - 1, document.lineAt(document.lineCount - 1).text.length);
					const range = new vscode.Range(start, end);
					editBuilder.replace(range, processedContent);
				});

				vscode.window.showInformationMessage('Latexdiff formula fixed successfully!');
			} else {
				vscode.window.showErrorMessage(`Error executing Python script: ${result.error}`);
			}

			// Clean up temporary files
			if (fs.existsSync(tempInputFile)) {
				fs.unlinkSync(tempInputFile);
			}
			if (fs.existsSync(tempOutputFile)) {
				fs.unlinkSync(tempOutputFile);
			}

		} catch (error) {
			vscode.window.showErrorMessage(`Error: ${error instanceof Error ? error.message : String(error)}`);
		}
	});

	context.subscriptions.push(disposable);
	context.subscriptions.push(fixDisposable);
}

/**
 * Execute the Python script and return the result
 */
async function executePythonScript(pythonPath: string, args: string[]): Promise<{ success: boolean; error?: string }> {
	return new Promise((resolve) => {
		let errorOutput = '';
		let stdoutOutput = '';

		const spawnProcess = childProcess.spawn(pythonPath, args, {
			cwd: __dirname
		});

		spawnProcess.stdout.on('data', (data: Buffer) => {
			const strData = data.toString('utf-8');
			stdoutOutput += strData;
			console.log(strData);
		});

		spawnProcess.stderr.on('data', (data: Buffer) => {
			const strData = data.toString('utf-8');
			errorOutput += strData;
			console.error(strData);
		});

		spawnProcess.on('close', (code: number) => {
			if (code === 0) {
				resolve({ success: true });
			} else {
				resolve({ success: false, error: errorOutput || `Process exited with code ${code}` });
			}
		});

		spawnProcess.on('error', (error: Error) => {
			resolve({ success: false, error: error.message });
		});
	});
}

// This method is called when your extension is deactivated
export function deactivate() {}
