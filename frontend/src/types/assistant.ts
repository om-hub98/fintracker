export interface AssistantChatRequest {
  question: string;
  start_date?: string;
  end_date?: string;
}

export interface AssistantChatResponse {
  answer: string;
  tool_used?: string | null;
  verified_data?: any;
}

export interface ChatMessage {
  id: string;
  sender: 'user' | 'assistant';
  content: string;
  timestamp: string;
  toolUsed?: string | null;
  verifiedData?: any;
  isLoading?: boolean;
}

