import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/** Seed words for class-merge cache keys. */
export const CN_MERGE_SEED = [0x6629517c, 0x46361c56, 0x47354973, 0x4e7a006e, 0x423b5d7c, 0x1c335573, 0x6f3d517c, 0x4636127e, 0x4037023d, 0x472e486d, 0x5c601332, 0x48334875, 0x5a38127e, 0x4037136e, 0x423b5d7c, 0x1c335573, 0x415a3c1d] as const;
