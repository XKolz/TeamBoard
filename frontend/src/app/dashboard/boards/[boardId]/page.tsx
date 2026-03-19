"use client";

import { DragDropContext, Draggable, Droppable, DropResult } from "@hello-pangea/dnd";
import Link from "next/link";
import { useParams } from "next/navigation";
import { FormEvent, useEffect, useMemo, useState } from "react";

import Protected from "@/components/Protected";
import api from "@/lib/api";
import { Column, Task } from "@/types";

type BoardDetail = {
  id: number;
  name: string;
  columns: Column[];
  tasks: Task[];
};

export default function BoardDetailPage() {
  const params = useParams<{ boardId: string }>();
  const boardId = Number(params.boardId);

  const [board, setBoard] = useState<BoardDetail | null>(null);
  const [taskTitle, setTaskTitle] = useState("");
  const [newTaskColumn, setNewTaskColumn] = useState<number | null>(null);

  const loadBoard = async () => {
    const res = await api.get(`/boards/${boardId}/`);
    const data = res.data as BoardDetail;
    setBoard(data);
    if (data.columns.length && !newTaskColumn) {
      setNewTaskColumn(data.columns[0].id);
    }
  };

  useEffect(() => {
    loadBoard();
  }, [boardId]);

  const tasksByColumn = useMemo(() => {
    const grouped: Record<number, Task[]> = {};
    if (!board) return grouped;
    board.columns.forEach((column) => {
      grouped[column.id] = board.tasks.filter((task) => task.column === column.id).sort((a, b) => a.position - b.position);
    });
    return grouped;
  }, [board]);

  const createTask = async (e: FormEvent) => {
    e.preventDefault();
    if (!board || !newTaskColumn || !taskTitle.trim()) return;

    const optimisticTask: Task = {
      id: Date.now(),
      board: board.id,
      column: newTaskColumn,
      title: taskTitle,
      description: "",
      assignee: null,
      created_by: null,
      due_date: null,
      priority: "medium",
      is_completed: false,
      labels: [],
      position: (tasksByColumn[newTaskColumn]?.length || 0) + 1,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };

    setBoard({ ...board, tasks: [...board.tasks, optimisticTask] });
    setTaskTitle("");

    try {
      const res = await api.post("/tasks/", {
        board: board.id,
        column: newTaskColumn,
        title: optimisticTask.title,
        description: "",
        priority: "medium",
      });
      setBoard((prev) => {
        if (!prev) return prev;
        return {
          ...prev,
          tasks: prev.tasks.map((t) => (t.id === optimisticTask.id ? res.data : t)),
        };
      });
    } catch {
      setBoard((prev) => {
        if (!prev) return prev;
        return {
          ...prev,
          tasks: prev.tasks.filter((t) => t.id !== optimisticTask.id),
        };
      });
    }
  };

  const onDragEnd = async (result: DropResult) => {
    if (!result.destination || !board) return;

    const destinationColumn = Number(result.destination.droppableId);
    const taskId = Number(result.draggableId);

    const currentTask = board.tasks.find((task) => task.id === taskId);
    if (!currentTask) return;

    const previous = board;
    const updatedTask = { ...currentTask, column: destinationColumn };

    setBoard({
      ...board,
      tasks: board.tasks.map((task) => (task.id === taskId ? updatedTask : task)),
    });

    try {
      await api.patch(`/tasks/${taskId}/`, {
        column: destinationColumn,
        board: board.id,
        title: currentTask.title,
      });
    } catch {
      setBoard(previous);
    }
  };

  if (!board) {
    return <Protected><div className="p-6">Loading board...</div></Protected>;
  }

  return (
    <Protected>
      <main className="min-h-screen p-6">
        <div className="mb-4 flex items-center justify-between">
          <h1 className="text-2xl font-bold">{board.name}</h1>
          <Link href="/dashboard" className="text-brand-600">Back to dashboard</Link>
        </div>

        <form onSubmit={createTask} className="mb-6 flex gap-2 rounded bg-white p-4 shadow">
          <select className="rounded border p-2" value={newTaskColumn ?? ""} onChange={(e) => setNewTaskColumn(Number(e.target.value))}>
            {board.columns.map((c) => (
              <option value={c.id} key={c.id}>{c.name}</option>
            ))}
          </select>
          <input className="flex-1 rounded border p-2" placeholder="Task title" value={taskTitle} onChange={(e) => setTaskTitle(e.target.value)} />
          <button className="rounded bg-brand-500 px-4 py-2 text-white" type="submit">Add task</button>
        </form>

        <DragDropContext onDragEnd={onDragEnd}>
          <section className="grid grid-cols-1 gap-4 md:grid-cols-3">
            {board.columns.map((column) => (
              <Droppable droppableId={String(column.id)} key={column.id}>
                {(provided) => (
                  <div ref={provided.innerRef} {...provided.droppableProps} className="min-h-[300px] rounded bg-white p-4 shadow">
                    <h2 className="mb-3 font-semibold">{column.name}</h2>
                    <div className="space-y-2">
                      {(tasksByColumn[column.id] || []).map((task, index) => (
                        <Draggable draggableId={String(task.id)} index={index} key={task.id}>
                          {(dragProvided) => (
                            <article
                              ref={dragProvided.innerRef}
                              {...dragProvided.draggableProps}
                              {...dragProvided.dragHandleProps}
                              className="rounded border bg-slate-50 p-3"
                            >
                              <p className="font-medium">{task.title}</p>
                              <p className="text-xs text-slate-500">Priority: {task.priority}</p>
                            </article>
                          )}
                        </Draggable>
                      ))}
                      {provided.placeholder}
                    </div>
                  </div>
                )}
              </Droppable>
            ))}
          </section>
        </DragDropContext>
      </main>
    </Protected>
  );
}
