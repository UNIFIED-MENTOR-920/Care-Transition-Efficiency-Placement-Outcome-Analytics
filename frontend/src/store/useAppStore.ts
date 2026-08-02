import { create } from 'zustand';

export interface ChatMessage {
  id: string;
  sender: 'user' | 'copilot';
  text: string;
  category?: string;
  timestamp: string;
}

interface AppState {
  theme: 'dark' | 'light';
  toggleTheme: () => void;
  
  startDate: string;
  endDate: string;
  setDateRange: (start: string, end: string) => void;

  terThreshold: number;
  backlogThreshold: number;
  cuThreshold: number;
  setThresholds: (ter: number, backlog: number, cu: number) => void;

  copilotOpen: boolean;
  toggleCopilot: () => void;
  setCopilotOpen: (open: boolean) => void;

  chatHistory: ChatMessage[];
  addChatMessage: (msg: ChatMessage) => void;
  clearChatHistory: () => void;
}

export const useAppStore = create<AppState>((set) => ({
  theme: 'dark',
  toggleTheme: () => set((state) => {
    const next = state.theme === 'dark' ? 'light' : 'dark';
    if (next === 'light') {
      document.documentElement.classList.remove('dark');
      document.documentElement.classList.add('light');
    } else {
      document.documentElement.classList.remove('light');
      document.documentElement.classList.add('dark');
    }
    return { theme: next };
  }),

  startDate: '',
  endDate: '',
  setDateRange: (start, end) => set({ startDate: start, endDate: end }),

  terThreshold: 0.35,
  backlogThreshold: 30.0,
  cuThreshold: 0.85,
  setThresholds: (ter, backlog, cu) => set({ terThreshold: ter, backlogThreshold: backlog, cuThreshold: cu }),

  copilotOpen: false,
  toggleCopilot: () => set((state) => ({ copilotOpen: !state.copilotOpen })),
  setCopilotOpen: (open) => set({ copilotOpen: open }),

  chatHistory: [
    {
      id: 'init_1',
      sender: 'copilot',
      text: 'Hello! I am your CareFlow AI Copilot. Ask me anything about care transitions, placement forecasts, capacity surges, or bottleneck risk analysis.',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  ],
  addChatMessage: (msg) => set((state) => ({ chatHistory: [...state.chatHistory, msg] })),
  clearChatHistory: () => set({ chatHistory: [] })
}));
