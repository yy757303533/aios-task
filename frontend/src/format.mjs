export function statusLabel(status) {
  if (status === "created") return "已创建";
  if (status === "collected") return "已收集证据";
  if (status === "analyzed") return "已生成草稿";
  return status || "未知";
}

export function statusTone(status) {
  if (status === "analyzed") return "ready";
  if (status === "collected") return "progress";
  return "neutral";
}

export function preferredArtifactOrder(artifacts) {
  const order = [
    "code-context.md",
    "evidence.md",
    "plan.md",
    "analysis.md",
    "result.md",
    "jira-comment.md",
    "regression-point.md",
  ];
  return [...artifacts].sort((a, b) => {
    const ai = order.indexOf(a);
    const bi = order.indexOf(b);
    if (ai === -1 && bi === -1) return a.localeCompare(b);
    if (ai === -1) return 1;
    if (bi === -1) return -1;
    return ai - bi;
  });
}
