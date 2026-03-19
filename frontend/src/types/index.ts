export type Workspace = {
  id: number;
  name: string;
  owner: number;
  created_at: string;
};

export type Board = {
  id: number;
  workspace: number;
  name: string;
  created_by: number | null;
  created_at: string;
};

export type Column = {
  id: number;
  board: number;
  name: string;
  position: number;
};

export type Task = {
  id: number;
  board: number;
  column: number;
  title: string;
  description: string;
  assignee: number | null;
  created_by: number | null;
  due_date: string | null;
  priority: "low" | "medium" | "high";
  is_completed: boolean;
  labels: number[];
  position: number;
  created_at: string;
  updated_at: string;
};
