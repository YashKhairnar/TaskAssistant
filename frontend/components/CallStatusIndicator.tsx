'use client';

import { useState, useEffect, useRef } from 'react';
import { getCallStatus, CallStatus } from '@/lib/api';

export default function CallStatusIndicator() {
  const [callStatus, setCallStatus] = useState<CallStatus>({
    is_active: false,
    active_call_count: 0,
    status: 'idle'
  });
  const [isLoading, setIsLoading] = useState(true);
  const [isVisible, setIsVisible] = useState(false);
  const [isFadingOut, setIsFadingOut] = useState(false);
  const wasActiveRef = useRef(false);

  useEffect(() => {
    // Poll for call status every 2 seconds
    const pollCallStatus = async () => {
      try {
        const status = await getCallStatus();
        setCallStatus(status);
        
        // Handle visibility transitions
        if (status.is_active) {
          if (!wasActiveRef.current) {
            // Call just became active - show with fade in
            setIsVisible(true);
            setIsFadingOut(false);
            wasActiveRef.current = true;
          }
          // If already active, keep it visible (no change needed)
        } else {
          // Call is not active
          if (wasActiveRef.current) {
            // Call just ended - fade out
            setIsFadingOut(true);
            wasActiveRef.current = false;
            
            // Hide after fade out animation completes
            setTimeout(() => {
              setIsVisible(false);
              setIsFadingOut(false);
            }, 500); // Match animation duration
          }
          // If already not active and not visible, keep it hidden (no change needed)
        }
      } catch (error) {
        console.error('Error polling call status:', error);
      } finally {
        setIsLoading(false);
      }
    };

    // Initial fetch
    pollCallStatus();

    // Set up polling interval
    const interval = setInterval(pollCallStatus, 2000);

    return () => clearInterval(interval);
  }, []);

  if (isLoading || (!isVisible && !isFadingOut)) {
    return null;
  }

  return (
    <div 
      className={`fixed top-4 right-4 z-50 transition-opacity duration-500 ${
        isFadingOut ? 'opacity-0' : 'opacity-100 animate-fade-in'
      }`}
    >
      <div className={`glass-effect rounded-xl shadow-2xl border-2 border-green-400/50 p-4 ${
        isFadingOut ? '' : 'animate-pulse'
      }`}>
        <div className="flex items-center gap-3">
          {/* Animated pulse indicator */}
          <div className="relative">
            <div className="w-4 h-4 bg-green-500 rounded-full animate-ping absolute"></div>
            <div className="w-4 h-4 bg-green-600 rounded-full relative"></div>
          </div>
          
          {/* Call icon */}
          <div className="p-2 bg-gradient-to-br from-green-500 to-emerald-600 rounded-lg">
            <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
            </svg>
          </div>

          {/* Status text */}
          <div className="flex flex-col">
            <span className="text-sm font-bold text-green-800">
              Call Active
            </span>
            <span className="text-xs text-green-600 font-medium">
              Talking to agent...
            </span>
          </div>

          {/* Wave animation */}
          <div className="flex items-center gap-1 ml-2">
            <div className="w-1 h-4 bg-green-500 rounded-full animate-pulse" style={{ animationDelay: '0s' }}></div>
            <div className="w-1 h-6 bg-green-500 rounded-full animate-pulse" style={{ animationDelay: '0.2s' }}></div>
            <div className="w-1 h-4 bg-green-500 rounded-full animate-pulse" style={{ animationDelay: '0.4s' }}></div>
            <div className="w-1 h-5 bg-green-500 rounded-full animate-pulse" style={{ animationDelay: '0.6s' }}></div>
            <div className="w-1 h-4 bg-green-500 rounded-full animate-pulse" style={{ animationDelay: '0.8s' }}></div>
          </div>
        </div>
      </div>
    </div>
  );
}

