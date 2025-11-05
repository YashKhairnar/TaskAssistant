export interface Task {
  id: number;
  title: string;
  description: string | null;
  priority: number;
  status: string;
  due_date: string | null;
  estimate_mins: number | null;
  created_at: string;
}

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function fetchTasks(): Promise<Task[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/tasks`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
      cache: 'no-store',
    });

    if (!response.ok) {
      throw new Error(`Failed to fetch tasks: ${response.statusText}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error fetching tasks:', error);
    throw error;
  }
}

export function getPriorityColor(priority: number): string {
  switch (priority) {
    case 1:
      return 'bg-red-100 text-red-800 border-red-300';
    case 2:
      return 'bg-orange-100 text-orange-800 border-orange-300';
    case 3:
      return 'bg-yellow-100 text-yellow-800 border-yellow-300';
    case 4:
      return 'bg-green-100 text-green-800 border-green-300';
    default:
      return 'bg-gray-100 text-gray-800 border-gray-300';
  }
}

export function getPriorityLabel(priority: number): string {
  switch (priority) {
    case 1:
      return 'Urgent';
    case 2:
      return 'High';
    case 3:
      return 'Medium';
    case 4:
      return 'Low';
    default:
      return 'Unknown';
  }
}

export function getStatusColor(status: string): string {
  switch (status.toLowerCase()) {
    case 'todo':
      return 'bg-gray-100 text-gray-800 border-gray-300';
    case 'in-progress':
      return 'bg-blue-100 text-blue-800 border-blue-300';
    case 'done':
      return 'bg-green-100 text-green-800 border-green-300';
    default:
      return 'bg-gray-100 text-gray-800 border-gray-300';
  }
}

export function formatDate(dateString: string | null): string {
  if (!dateString) return 'No due date';
  const date = new Date(dateString);
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
}

export function formatEstimate(estimateMins: number | null): string {
  if (!estimateMins) return 'No estimate';
  if (estimateMins < 60) {
    return `${estimateMins} min`;
  }
  const hours = Math.floor(estimateMins / 60);
  const minutes = estimateMins % 60;
  if (minutes === 0) {
    return `${hours} hr`;
  }
  return `${hours} hr ${minutes} min`;
}

export interface Subtask {
  id: number;
  task_id: number;
  title: string;
  estimate_mins: number;
  status: string;
}

export async function planTask(taskId: number): Promise<Subtask[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/plan/${taskId}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      throw new Error(`Failed to plan task: ${response.statusText}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error planning task:', error);
    throw error;
  }
}

export async function fetchSubtasks(taskId: number): Promise<Subtask[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/tasks/${taskId}/subtasks`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      throw new Error(`Failed to fetch subtasks: ${response.statusText}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error fetching subtasks:', error);
    throw error;
  }
}

export interface TaskCreate {
  title: string;
  description?: string;
  priority?: number;
  status?: string;
  due_date?: string;
  estimate_mins?: number;
}

export async function createTask(task: TaskCreate): Promise<Task> {
  try {
    const response = await fetch(`${API_BASE_URL}/tasks`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(task),
    });

    if (!response.ok) {
      throw new Error(`Failed to create task: ${response.statusText}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error creating task:', error);
    throw error;
  }
}

export interface CallStatus {
  is_active: boolean;
  active_call_count: number;
  status: 'active' | 'idle';
}

export async function getCallStatus(): Promise<CallStatus> {
  try {
    const response = await fetch(`${API_BASE_URL}/telnyx/calls/status`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
      cache: 'no-store',
    });

    if (!response.ok) {
      throw new Error(`Failed to fetch call status: ${response.statusText}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error fetching call status:', error);
    // Return default status on error
    return { is_active: false, active_call_count: 0, status: 'idle' };
  }
}

