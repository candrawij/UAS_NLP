interface Props {
  label: string;
  size?: "sm" | "md";
}

export default function AspectBadge({ label, size = "sm" }: Props) {
  return (
    <span
      className={`
        inline-flex items-center bg-forest-100 text-forest-700
        font-medium rounded-full border border-forest-200
        ${size === "sm" ? "text-xs px-2.5 py-0.5" : "text-sm px-3 py-1"}
      `}
    >
      {label}
    </span>
  );
}
