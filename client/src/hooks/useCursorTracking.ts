import { useEffect, useRef, useState } from "react";

type RefLike<T> = {
  current: T | null;
};

export type CursorTrackingState = {
  clientX: number;
  clientY: number;

  x: number;
  y: number;

  percentX: number;
  percentY: number;

  isInside: boolean;

  hasMoved: boolean;
};

const initialState: CursorTrackingState = {
  clientX: 0,
  clientY: 0,
  x: 0,
  y: 0,
  percentX: 0,
  percentY: 0,
  isInside: false,
  hasMoved: false,
};

type UseCursorTrackingOptions = {
  enabled?: boolean;
  clampToContainer?: boolean;
};

export function useCursorTracking<T extends HTMLElement>(
  containerRef: RefLike<T>,
  options: UseCursorTrackingOptions = {}
) {
  const { enabled = true, clampToContainer = false } = options;

  const [state, setState] = useState<CursorTrackingState>(initialState);

  const eventRef = useRef<PointerEvent | null>(null);
  const frameRef = useRef<number | null>(null);

  useEffect(() => {
    if (!enabled) return;

    const update = () => {
      frameRef.current = null;

      const event = eventRef.current;
      const container = containerRef.current;

      if (!event || !container) return;

      const rect = container.getBoundingClientRect();

      const rawX = event.clientX - rect.left;
      const rawY = event.clientY - rect.top;

      const isInside =
        rawX >= 0 &&
        rawY >= 0 &&
        rawX <= rect.width &&
        rawY <= rect.height;

      let x = rawX;
      let y = rawY;

      if (clampToContainer) {
        x = Math.min(Math.max(rawX, 0), rect.width);
        y = Math.min(Math.max(rawY, 0), rect.height);
      }

      const percentX = rect.width > 0 ? (x / rect.width) * 100 : 0;
      const percentY = rect.height > 0 ? (y / rect.height) * 100 : 0;

      setState({
        clientX: event.clientX,
        clientY: event.clientY,
        x,
        y,
        percentX,
        percentY,
        isInside,
        hasMoved: true,
      });
    };

    const handlePointerMove = (event: PointerEvent) => {
      eventRef.current = event;

      if (frameRef.current === null) {
        frameRef.current = requestAnimationFrame(update);
      }
    };

    window.addEventListener("pointermove", handlePointerMove, {
      passive: true,
    });

    return () => {
      window.removeEventListener("pointermove", handlePointerMove);

      if (frameRef.current !== null) {
        cancelAnimationFrame(frameRef.current);
      }
    };
  }, [enabled, clampToContainer, containerRef]);

  return state;
}