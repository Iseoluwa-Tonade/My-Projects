'use server';

import { generate } from '@genkit-ai/ai';
import { defineFlow } from '@genkit-ai/flow';
import { z } from 'zod';
import { geminiPro } from 'genkitx-gemini';

export const ExecuteAITaskInputSchema = z.object({
  context: z.record(z.string()),
  prompt: z.string(),
});

export const executeAITaskFlow = defineFlow(
  {
    name: 'executeAITask',
    inputSchema: ExecuteAITaskInputSchema,
    outputSchema: z.string(),
  },
  async ({ context, prompt }) => {
    const llmResponse = await generate({
      model: geminiPro,
      prompt: `
        You are an AI assistant tasked with performing a specific task based on the provided context.

        Task: "${prompt}"

        Context:
        ${Object.entries(context)
          .map(([key, value]) => `* ${key}: ${value}`)
          .join('\n')}

        Based on the context, perform the task and return only the direct result.
      `,
    });

    return llmResponse.text();
  }
);
