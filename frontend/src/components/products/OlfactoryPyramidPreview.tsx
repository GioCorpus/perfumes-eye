import { Sparkles, Droplet, TreePine } from 'lucide-react';

export interface OlfactoryNote {
  name: string;
  description?: string;
}

export interface OlfactoryPyramidProps {
  topNotes: OlfactoryNote[];
  heartNotes: OlfactoryNote[];
  baseNotes: OlfactoryNote[];
  className?: string;
}

const NOTE_ICONS = {
  top: Sparkles,
  heart: Droplet,
  base: TreePine,
};

const NOTE_LABELS = {
  top: 'Notas de salida',
  heart: 'Notas de corazón',
  base: 'Notas de fondo',
};

const NOTE_COLORS = {
  top: 'text-champagne',
  heart: 'text-rose-600',
  base: 'text-amber-800',
};

interface PyramidLevelProps {
  level: 'top' | 'heart' | 'base';
  notes: OlfactoryNote[];
  width: string;
}

function PyramidLevel({ level, notes, width }: PyramidLevelProps) {
  const Icon = NOTE_ICONS[level];
  const label = NOTE_LABELS[level];
  const color = NOTE_COLORS[level];

  return (
    <div className="flex flex-col items-center" style={{ width }}>
      <div className="flex items-center justify-center w-10 h-10 rounded-full bg-surface-alt mb-3" aria-hidden="true">
        <Icon className={`h-5 w-5 ${color}`} />
      </div>
      <h4 className="font-display text-sm font-medium text-ink mb-2 text-center">{label}</h4>
      <ul className="space-y-1 w-full text-center">
        {notes.map((note, index) => (
          <li key={`${level}-${index}`} className="font-ui text-xs text-muted">
            {note.name}
            {note.description && <span className="text-muted/60 ml-1">({note.description})</span>}
          </li>
        ))}
      </ul>
    </div>
  );
}

export function OlfactoryPyramidPreview({
  topNotes,
  heartNotes,
  baseNotes,
  className = '',
}: OlfactoryPyramidProps) {
  return (
    <div
      className={`relative flex items-end justify-center gap-4 py-8 ${className}`}
      role="img"
      aria-label="Pirámide olfativa de la fragancia"
    >
      {/* Pyramid shape background */}
      <div className="absolute inset-0 flex items-end justify-center pointer-events-none" aria-hidden="true">
        <div className="relative">
          <div className="w-48 h-32 bg-champagne/10 rounded-t-lg" style={{ clipPath: 'polygon(50% 0%, 0% 100%, 100% 100%)' }} />
        </div>
      </div>

      <div className="relative flex items-end justify-center gap-4 z-10">
        <PyramidLevel level="base" notes={baseNotes} width="40%" />
        <PyramidLevel level="heart" notes={heartNotes} width="30%" />
        <PyramidLevel level="top" notes={topNotes} width="20%" />
      </div>

      {/* Connecting lines */}
      <div className="absolute bottom-20 left-1/2 -translate-x-1/2 w-0.5 h-16 bg-champagne/30" aria-hidden="true" />
      <div className="absolute bottom-36 left-1/2 -translate-x-1/2 w-0.5 h-16 bg-champagne/30" aria-hidden="true" />
    </div>
  );
}