'use server';

import { run } from '@genkit-ai/flow';
import { executeAITaskFlow } from '@/ai/flows/execute-ai-task';

export async function executeAITaskAction(
  context: Record<string, string>,
  prompt: string
) {
  return await run(executeAITaskFlow, { context, prompt });
}
