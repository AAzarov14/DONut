import { cn } from "@/utils"

const Skeleton = ({ className="" } : { className?:string }) => {
  return (
    <div className={cn("bg-text/50 animate-pulse h-full w-full", className)} />
  )
}

export default Skeleton