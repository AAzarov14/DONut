import { create } from "zustand";

interface GlobalStore {
  isSidebarOpen: boolean;

  toggleSidebar: () => void;
}

const useGlobalStore = create<GlobalStore>((set) => ({
  isSidebarOpen: false,

  toggleSidebar: () => set((state) => ({isSidebarOpen: !state.isSidebarOpen}))
}))

export default useGlobalStore;