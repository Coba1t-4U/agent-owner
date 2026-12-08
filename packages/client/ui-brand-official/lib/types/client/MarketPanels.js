import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
const caseUrl = 'http://127.0.0.1:8800/?mode=import';
const resultsUrl = 'http://127.0.0.1:8800/?mode=results';
/** The local case editor lives in the official Harness main-panel system. */
export function MarketCasePanel() {
    return _jsx("iframe", { title: "\u6848\u4EF6\u5BFC\u5165\u4E0E\u5E02\u573A\u8F93\u5165", src: caseUrl, style: { width: '100%', height: '100%', border: 0, background: '#f4f7fb' } });
}
/** The existing right Sidebar owns open/close and width; this is only its content. */
export function MarketResultsPanel(_props) {
    return _jsx("iframe", { title: "\u76D1\u7BA1\u5206\u6790\u7ED3\u679C", src: resultsUrl, style: { width: '100%', height: '100%', border: 0, background: '#fff' } });
}
export function MarketPanelIcon({ size }) {
    return _jsxs("svg", { width: size, height: size, viewBox: "0 0 24 24", fill: "none", "aria-hidden": "true", children: [_jsx("circle", { cx: "12", cy: "12", r: "9", stroke: "currentColor", strokeWidth: "1.7" }), _jsx("path", { d: "m13.6 4.8-6.1 8h4.2l-1.3 6.4 6.1-8h-4.2z", fill: "currentColor" })] });
}
//# sourceMappingURL=MarketPanels.js.map