import { create } from "zustand";
import api from "@/utils/api";
import {
  setActiveWorkspaceId,
  getActiveWorkspaceId,
} from "@/utils/workspaceSession";

type Workspace = {
  id: string;
  name: string;
  currency: string;
  role: "owner" | "admin" | "member" | "viewer";
};

type workspaceStore = {
  isLoading: boolean;
  activeWorkspaceId: string | null;
  workspaces: Array<Workspace> | null;
  error: string | null;
};

export const useWorkspaceStore = create<workspaceStore>(() => ({
  isLoading: true,
  activeWorkspaceId: getActiveWorkspaceId(),
  workspaces: null,
  error: null,
}));

export const loadWorkspaces = async () => {
  useWorkspaceStore.setState({ isLoading: true });
  try {
    const { data } = await api.get<Workspace[]>("/workspaces/");
    const saved_workspace_id = useWorkspaceStore.getState().activeWorkspaceId;
    const stillValid = data.some((w) => w.id === saved_workspace_id);
    const activeId = stillValid ? saved_workspace_id : (data[0]?.id ?? null);
    useWorkspaceStore.setState({
      workspaces: data,
      activeWorkspaceId: activeId,
    });
    setActiveWorkspaceId(activeId);
  } catch (err) {
    console.error("Failed to load workspaces:", err);
    useWorkspaceStore.setState({
      error: "No se pudieron cargar los workspaces.",
    });
  } finally {
    useWorkspaceStore.setState({ isLoading: false });
  }
};

export const switchWorkspace = (id: string) => {
  if (id === useWorkspaceStore.getState().activeWorkspaceId) return;
  setActiveWorkspaceId(id);
  useWorkspaceStore.setState({ activeWorkspaceId: id });
};
