import type { InjectFace, PropsLocale, PropsRuntime } from '@deepseek-ai/dsh-client-ui-slots';
export declare const MODEL_LOCALE = "restorationModels";
export declare const zh: {
    knowledge: string;
    choose: string;
    selected: string;
    builtins: string;
    clear: string;
    loading: string;
    empty: string;
    retry: string;
    retryEdit: string;
};
export declare const en: {
    knowledge: string;
    choose: string;
    selected: string;
    builtins: string;
    clear: string;
    loading: string;
    empty: string;
    retry: string;
    retryEdit: string;
};
declare module '@deepseek-ai/dsh-client-ui-slots' {
    interface LocaleNamespaceMap {
        restorationModels: keyof typeof zh;
    }
}
interface RestorationModelControlsInjected {
    loadModels(signal: AbortSignal): Promise<readonly string[]>;
    openKnowledge(): void;
}
type Props = PropsRuntime<'conversation.input.right'> & PropsLocale<typeof MODEL_LOCALE> & InjectFace<RestorationModelControlsInjected>;
export declare function RestorationModelControls({ useInput, inputActions, t, loadModels, openKnowledge }: Props): import("react").JSX.Element;
export {};
//# sourceMappingURL=RestorationModels.d.ts.map