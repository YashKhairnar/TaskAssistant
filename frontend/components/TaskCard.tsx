'use client';

import { useState } from 'react';
import { Task, Subtask, getPriorityColor, getPriorityLabel, getStatusColor, formatDate, formatEstimate, planTask, fetchSubtasks } from '@/lib/api';

interface TaskCardProps {
  task: Task;
  onRefresh?: () => void;
}

export default function TaskCard({ task, onRefresh }: TaskCardProps) {
  const [isPlanning, setIsPlanning] = useState(false);
  const [isLoadingSubtasks, setIsLoadingSubtasks] = useState(false);
  const [subtasks, setSubtasks] = useState<Subtask[]>([]);
  const [showSubtasks, setShowSubtasks] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handlePlan = async () => {
    setIsPlanning(true);
    setError(null);
    try {
      await planTask(task.id);
      if (onRefresh) {
        onRefresh();
      }
      // Show success message
      alert(`Task "${task.title}" has been planned successfully!`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to plan task');
    } finally {
      setIsPlanning(false);
    }
  };

  const handleViewSubtasks = async () => {
    if (showSubtasks && subtasks.length > 0) {
      setShowSubtasks(false);
      return;
    }

    setIsLoadingSubtasks(true);
    setError(null);
    try {
      const subs = await fetchSubtasks(task.id);
      setSubtasks(subs);
      setShowSubtasks(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch subtasks');
    } finally {
      setIsLoadingSubtasks(false);
    }
  };

  const isCompleted = task.status.toLowerCase() === 'done';

  return (
    <div className={`glass-effect rounded-2xl shadow-lg p-6 card-hover border-2 ${
      isCompleted 
        ? 'border-green-300 bg-gradient-to-br from-green-50 to-emerald-50' 
        : 'border-gray-200/50 hover:border-blue-300/50'
    }`}>
      <div className="flex items-start justify-between mb-5">
        <div className="flex items-start gap-3 flex-1 pr-4">
          {isCompleted && (
            <div className="flex-shrink-0 mt-1 animate-fade-in">
              <div className="w-10 h-10 rounded-full bg-gradient-to-br from-green-500 to-emerald-600 flex items-center justify-center shadow-lg shadow-green-500/30">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                </svg>
              </div>
            </div>
          )}
          <div className="flex-1">
            <h3 className={`text-xl font-bold flex items-center gap-2 leading-tight ${
              isCompleted ? 'text-green-800 line-through opacity-75' : 'text-gray-900'
            }`}>
              {task.title}
              {isCompleted && (
                <span className="text-xs font-semibold bg-green-200 text-green-900 px-2.5 py-1 rounded-full border border-green-300">
                  ✓ Completed
                </span>
              )}
            </h3>
          </div>
        </div>
        <div className="flex gap-2 flex-shrink-0">
          {!isCompleted && (
            <span
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold border shadow-sm ${getPriorityColor(
                task.priority
              )}`}
            >
              {getPriorityLabel(task.priority)}
            </span>
          )}
          <span
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold border shadow-sm ${getStatusColor(
              task.status
            )}`}
          >
            {task.status.charAt(0).toUpperCase() + task.status.slice(1)}
          </span>
        </div>
      </div>

      {task.description && (
        <p className="text-gray-600 mb-5 line-clamp-2 leading-relaxed">{task.description}</p>
      )}

      <div className="flex flex-wrap gap-4 text-sm text-gray-600 mb-5">
        {task.due_date && (
          <div className="flex items-center gap-1">
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"
              />
            </svg>
            <span>{formatDate(task.due_date)}</span>
          </div>
        )}

        {task.estimate_mins && (
          <div className="flex items-center gap-1">
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"
              />
            </svg>
            <span>{formatEstimate(task.estimate_mins)}</span>
          </div>
        )}

        <div className="flex items-center gap-1">
          <svg
            className="w-4 h-4"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"
            />
          </svg>
          <span>ID: {task.id}</span>
        </div>
      </div>

      {error && (
        <div className="mb-4 p-3 bg-red-50 border-2 border-red-200 rounded-xl text-red-700 text-sm font-medium animate-fade-in">
          <div className="flex items-center gap-2">
            <svg className="w-4 h-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            {error}
          </div>
        </div>
      )}

      {isCompleted && (
        <div className="mb-4 p-4 bg-gradient-to-r from-green-100 to-emerald-100 border-2 border-green-300 rounded-xl animate-fade-in">
          <div className="flex items-center gap-3 text-green-800">
            <div className="p-1.5 bg-green-500 rounded-lg">
              <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <span className="font-bold text-sm">Task Completed Successfully! 🎉</span>
          </div>
        </div>
      )}

      <div className="flex gap-3 flex-wrap">
        <button
          onClick={handlePlan}
          disabled={isPlanning || isCompleted}
          className={`flex-1 min-w-[120px] px-4 py-2.5 rounded-xl disabled:cursor-not-allowed transition-all duration-300 flex items-center justify-center gap-2 font-semibold shadow-md ${
            isCompleted 
              ? 'bg-gray-200 text-gray-400 cursor-not-allowed shadow-none' 
              : 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white hover:from-blue-700 hover:to-indigo-700 disabled:from-blue-400 disabled:to-indigo-400 hover:shadow-lg hover:shadow-blue-500/30 transform hover:scale-105 disabled:transform-none'
          }`}
        >
          {isPlanning ? (
            <>
              <svg className="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              <span>Planning...</span>
            </>
          ) : (
            <>
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
              </svg>
              <span>Auto-Plan</span>
            </>
          )}
        </button>

        <button
          onClick={handleViewSubtasks}
          disabled={isLoadingSubtasks}
          className={`flex-1 min-w-[120px] px-4 py-2.5 rounded-xl disabled:cursor-not-allowed transition-all duration-300 flex items-center justify-center gap-2 font-semibold shadow-md ${
            isCompleted
              ? 'bg-gradient-to-r from-green-600 to-emerald-600 text-white hover:from-green-700 hover:to-emerald-700 disabled:from-green-400 disabled:to-emerald-400 hover:shadow-lg hover:shadow-green-500/30 transform hover:scale-105 disabled:transform-none'
              : 'bg-gradient-to-r from-gray-600 to-gray-700 text-white hover:from-gray-700 hover:to-gray-800 disabled:from-gray-400 disabled:to-gray-500 hover:shadow-lg hover:shadow-gray-500/30 transform hover:scale-105 disabled:transform-none'
          }`}
        >
          {isLoadingSubtasks ? (
            <>
              <svg className="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              <span>Loading...</span>
            </>
          ) : (
            <>
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01" />
              </svg>
              <span>{showSubtasks ? 'Hide Subtasks' : 'View Subtasks'}</span>
            </>
          )}
        </button>
      </div>

      {showSubtasks && (
        <div className="mt-5 pt-5 border-t border-gray-200/50 animate-fade-in">
          {subtasks.length === 0 ? (
            <div className="text-center py-4">
              <p className="text-sm text-gray-500 font-medium">
                No subtasks found. Click "Auto-Plan" to create subtasks.
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              <h4 className="text-sm font-bold text-gray-800 mb-3 flex items-center gap-2">
                <svg className="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                </svg>
                Subtasks ({subtasks.length})
              </h4>
              {subtasks.map((subtask) => (
                <div key={subtask.id} className="bg-gradient-to-r from-gray-50 to-blue-50 rounded-xl p-4 border border-gray-200/50 hover:border-blue-300/50 transition-all duration-200 hover:shadow-sm">
                  <div className="flex-1">
                    <p className="text-sm font-semibold text-gray-900 mb-1">{subtask.title}</p>
                    <div className="flex items-center gap-3 text-xs text-gray-600">
                      <span className="flex items-center gap-1">
                        <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                        {formatEstimate(subtask.estimate_mins)}
                      </span>
                      <span className="w-1 h-1 bg-gray-400 rounded-full"></span>
                      <span className="capitalize">{subtask.status}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

