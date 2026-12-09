import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { boardApi } from '../api/boardApi';
import { taskApi } from '../api/taskApi';
import { useAuth } from './AuthContext';

const BoardContext = createContext(null);

export const BoardProvider = ({ children }) => {
  const { isAuthenticated } = useAuth();
  const [boards, setBoards] = useState([]);
  const [activeBoard, setActiveBoard] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loadingBoards, setLoadingBoards] = useState(false);
  const [loadingActiveBoard, setLoadingActiveBoard] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [priorityFilter, setPriorityFilter] = useState('All');
  const [notification, setNotification] = useState(null);

  const showNotification = (message, type = 'info') => {
    setNotification({ message, type });
    setTimeout(() => setNotification(null), 4000);
  };

  const selectBoard = async (boardId) => {
    try {
      setLoadingActiveBoard(true);
      const boardData = await boardApi.getBoardById(boardId);
      setActiveBoard(boardData);
      setTasks(boardData.tasks || []);
    } catch (err) {
      showNotification(err.message, 'error');
    } finally {
      setLoadingActiveBoard(false);
    }
  };

  const fetchBoards = useCallback(async () => {
    if (!isAuthenticated) return;
    try {
      setLoadingBoards(true);
      const list = await boardApi.getBoards();
      setBoards(list);
      if (list.length > 0 && !activeBoard) {
        selectBoard(list[0].id);
      } else if (list.length === 0) {
        const created = await boardApi.createBoard({
          title: 'My First Workspace',
          description: 'Powered by FastAPI v2 + React',
        });
        setBoards([created]);
        selectBoard(created.id);
      }
    } catch (err) {
      showNotification(err.message, 'error');
    } finally {
      setLoadingBoards(false);
    }
  }, [isAuthenticated, activeBoard]);

  useEffect(() => {
    if (isAuthenticated) {
      fetchBoards();
    } else {
      setBoards([]);
      setActiveBoard(null);
      setTasks([]);
    }
  }, [isAuthenticated]);

  const createNewBoard = async (title, description) => {
    try {
      const created = await boardApi.createBoard({ title, description });
      setBoards((prev) => [created, ...prev]);
      await selectBoard(created.id);
      showNotification(`Board "${title}" created!`, 'success');
      return created;
    } catch (err) {
      showNotification(err.message, 'error');
      throw err;
    }
  };

  const deleteBoard = async (id) => {
    try {
      await boardApi.deleteBoard(id);
      const remaining = boards.filter((b) => b.id !== id);
      setBoards(remaining);
      if (activeBoard && activeBoard.id === id) {
        if (remaining.length > 0) {
          selectBoard(remaining[0].id);
        } else {
          setActiveBoard(null);
          setTasks([]);
        }
      }
      showNotification('Board archived', 'success');
    } catch (err) {
      showNotification(err.message, 'error');
    }
  };

  const createTask = async ({ title, description, priority, columnId, dueDate }) => {
    if (!activeBoard) return;
    try {
      const created = await taskApi.createTask({
        title,
        description,
        priority,
        column_id: columnId,
        board_id: activeBoard.id,
        due_date: dueDate || null,
      });
      setTasks((prev) => [...prev, created]);
      showNotification('Task created', 'success');
      return created;
    } catch (err) {
      showNotification(err.message, 'error');
      throw err;
    }
  };

  const updateTask = async (id, data) => {
    try {
      const updated = await taskApi.updateTask(id, {
        title: data.title,
        description: data.description,
        priority: data.priority,
        due_date: data.dueDate || null,
      });
      setTasks((prev) => prev.map((t) => (t.id === id ? updated : t)));
      showNotification('Task updated', 'success');
    } catch (err) {
      showNotification(err.message, 'error');
      throw err;
    }
  };

  const deleteTask = async (id) => {
    try {
      await taskApi.deleteTask(id);
      setTasks((prev) => prev.filter((t) => t.id !== id));
      showNotification('Task deleted', 'info');
    } catch (err) {
      showNotification(err.message, 'error');
    }
  };

  const handleDragEnd = async (result) => {
    const { destination, source, draggableId } = result;
    if (!destination) return;
    if (
      destination.droppableId === source.droppableId &&
      destination.index === source.index
    ) {
      return;
    }

    const taskId = Number(draggableId);
    const snapshot = [...tasks];
    const movedTask = tasks.find((t) => t.id === taskId);
    if (!movedTask) return;

    const sourceCol = source.droppableId;
    const destCol = destination.droppableId;
    let updatedTasks = [];

    if (sourceCol === destCol) {
      const colTasks = tasks
        .filter((t) => t.column_id === sourceCol)
        .sort((a, b) => a.order - b.order);
      const [removed] = colTasks.splice(source.index, 1);
      colTasks.splice(destination.index, 0, removed);
      const reindexed = colTasks.map((t, idx) => ({ ...t, order: idx }));
      const others = tasks.filter((t) => t.column_id !== sourceCol);
      updatedTasks = [...others, ...reindexed];
    } else {
      const sourceTasks = tasks
        .filter((t) => t.column_id === sourceCol && t.id !== taskId)
        .sort((a, b) => a.order - b.order)
        .map((t, idx) => ({ ...t, order: idx }));
      const destTasks = tasks
        .filter((t) => t.column_id === destCol)
        .sort((a, b) => a.order - b.order);
      destTasks.splice(destination.index, 0, { ...movedTask, column_id: destCol });
      const reindexedDest = destTasks.map((t, idx) => ({ ...t, order: idx }));
      const others = tasks.filter(
        (t) => t.column_id !== sourceCol && t.column_id !== destCol
      );
      updatedTasks = [...others, ...sourceTasks, ...reindexedDest];
    }

    setTasks(updatedTasks);

    try {
      await taskApi.moveTask(taskId, {
        destination_column_id: destCol,
        new_order: destination.index,
      });
    } catch (err) {
      setTasks(snapshot);
      showNotification('Failed to sync card movement. Changes reverted.', 'error');
    }
  };

  const filteredTasks = tasks.filter((task) => {
    const matchesSearch =
      task.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (task.description && task.description.toLowerCase().includes(searchQuery.toLowerCase()));
    const matchesPriority = priorityFilter === 'All' || task.priority === priorityFilter;
    return matchesSearch && matchesPriority;
  });

  return (
    <BoardContext.Provider
      value={{
        boards,
        activeBoard,
        tasks: filteredTasks,
        allTasks: tasks,
        loadingBoards,
        loadingActiveBoard,
        searchQuery,
        setSearchQuery,
        priorityFilter,
        setPriorityFilter,
        notification,
        showNotification,
        fetchBoards,
        selectBoard,
        createNewBoard,
        deleteBoard,
        createTask,
        updateTask,
        deleteTask,
        handleDragEnd,
      }}
    >
      {children}
    </BoardContext.Provider>
  );
};

export const useBoard = () => {
  const context = useContext(BoardContext);
  if (!context) {
    throw new Error('useBoard must be used within a BoardProvider');
  }
  return context;
};
