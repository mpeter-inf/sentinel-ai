import type { ButtonHTMLAttributes, PropsWithChildren } from 'react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';
// Local shadcn-style primitives; no remote component installer.
export function Button({className,...props}:ButtonHTMLAttributes<HTMLButtonElement>){return <button className={twMerge(clsx('rounded-md bg-cyan-700 px-4 py-2 font-medium hover:bg-cyan-600 disabled:opacity-40 focus-visible:outline focus-visible:outline-2',className))} {...props}/>}
export function Card({children}:PropsWithChildren){return <section className="rounded-xl border border-slate-700 bg-slate-900 p-5 min-w-0">{children}</section>}
