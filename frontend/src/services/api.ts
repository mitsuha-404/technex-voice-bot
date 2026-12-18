export interface AskResponse {
  answer: string;
  spoken_answer: string;
  found: boolean;
  outcome: 'ANSWERED' | 'UNKNOWN_IN_SCOPE' | 'OUT_OF_SCOPE';
}

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL as string | undefined) || 'http://127.0.0.1:8000';

/**
 * Send the finalized user speech text to the backend POST /ask endpoint.
 */
export async function askQuestion(
  text: string,
  sessionId: string
): Promise<AskResponse> {
  const response = await fetch(`${API_BASE_URL}/ask`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      text,
      session_id: sessionId,
    }),
  });

  if (!response.ok) {
    throw new Error(`Backend returned status ${response.status}`);
  }

  return (await response.json()) as AskResponse;
}
