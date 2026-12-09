import React from 'react';
import { Draggable } from '@hello-pangea/dnd';
import { Calendar, Trash2, GripVertical } from 'lucide-react';

const priorityStyles = {
  High: 'bg-rose-50 text-rose-700 border-rose-200',
  Medium: 'bg-amber-50 text-amber-700 border-amber-200',
  Low: 'bg-emerald-50 text-emerald-700 border-emerald-200',
};

export const TaskCard = ({ task, index, onSelectTask, onDeleteTask }) => {
  const formattedDate = task.due_date
    ? new Date(task.due_date).toLocaleDateString(undefined, {
        month: 'short',
        day: 'numeric',
      })
    : null;

  const isOverdue =
    task.due_date &&
    new Date(task.due_date) < new Date(new Date().setHours(0, 0, 0, 0));

  return (
    <Draggable draggableId={String(task.id)} index={index}>
      {(provided, snapshot) => (
        <div
          ref={provided.innerRef}
          {...provided.draggableProps}
          className={`group bg-white p-3.5 mb-2.5 rounded-xl border border-slate-200 shadow-sm hover:shadow-md transition-all duration-150 select-none cursor-pointer ${
            snapshot.isDragging
              ? 'shadow-xl ring-2 ring-emerald-500/50 rotate-[1.5deg] scale-[1.02] bg-white z-50'
              : ''
          }`}
          onClick={() => onSelectTask(task)}
        >
          <div className="flex items-center justify-between gap-2 mb-2">
            <div className="flex items-center gap-1.5">
              <div
                {...provided.dragHandleProps}
                className="text-slate-300 group-hover:text-slate-500 cursor-grab active:cursor-grabbing p-0.5 rounded hover:bg-slate-100 transition-colors"
                onClick={(e) => e.stopPropagation()}
              >
                <GripVertical className="w-3.5 h-3.5" />
              </div>
              <span
                className={`text-[11px] font-semibold px-2 py-0.5 rounded-md border ${
                  priorityStyles[task.priority] || priorityStyles.Medium
                }`}
              >
                {task.priority}
              </span>
            </div>

            <button
              onClick={(e) => {
                e.stopPropagation();
                if (window.confirm(`Delete card "${task.title}"?`)) {
                  onDeleteTask(task.id);
                }
              }}
              className="opacity-0 group-hover:opacity-100 p-1 text-slate-400 hover:text-rose-600 hover:bg-rose-50 rounded transition-all"
              title="Delete task"
            >
              <Trash2 className="w-3.5 h-3.5" />
            </button>
          </div>

          <h3 className="text-sm font-semibold text-slate-800 leading-snug group-hover:text-emerald-700 transition-colors line-clamp-2">
            {task.title}
          </h3>

          {task.description && (
            <p className="text-xs text-slate-500 mt-1 line-clamp-2 leading-relaxed">
              {task.description}
            </p>
          )}

          {formattedDate && (
            <div className="mt-3 pt-2.5 border-t border-slate-100 flex items-center gap-1.5 text-[11px]">
              <Calendar className={`w-3.5 h-3.5 ${isOverdue ? 'text-rose-500' : 'text-slate-400'}`} />
              <span className={isOverdue ? 'text-rose-600 font-semibold' : 'text-slate-500'}>
                {isOverdue ? `Overdue (${formattedDate})` : formattedDate}
              </span>
            </div>
          )}
        </div>
      )}
    </Draggable>
  );
};
