import { cn } from "@/utils";

interface FillSquareBtnProps {
  children: React.ReactNode;
  className?: string;
  onClick: () => unknown;
}

const FillSquareBtn = ({ children, className="", onClick }:FillSquareBtnProps) => {
  return (
    <button onClick={onClick} className={cn("p-2 min-h-full rounded-xl relative group overflow-hidden cursor-pointer", className)}>
      {children}
      <div className="bg-accent absolute inset-0 right-full group-hover:right-0 transition-all -z-1" />
    </button>
  )
}

export default FillSquareBtn