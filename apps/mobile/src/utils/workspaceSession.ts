import { createMMKV } from "react-native-mmkv";

const storage = createMMKV({ id: "workspace" });
const KEY = "activeWorkspaceId";

let cached: string | null = storage.getString(KEY) ?? null;

export function getActiveWorkspaceId(): string | null {
  return cached;
}

export function setActiveWorkspaceId(id: string | null) {
  cached = id;
  if (id) storage.set(KEY, id);
  else storage.remove(KEY);
}
