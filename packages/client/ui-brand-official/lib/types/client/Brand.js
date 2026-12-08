import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
/** 侧栏品牌图标：绿底白闪电。 */
function BoltMark({ size, className }) {
    return (_jsxs("svg", { className: className, width: size, height: size, viewBox: "0 0 40 40", role: "img", "aria-label": "\u65B0\u578B\u914D\u7535\u7CFB\u7EDF\u6062\u590D\u667A\u80FD\u4F53", children: [_jsx("rect", { x: "1", y: "1", width: "38", height: "38", rx: "10", fill: "#1f7a4d" }), _jsx("path", { d: "M23.2 5.5 11.5 22.5h7.2l-1.9 12 11.7-17.5h-7.2l1.9-11.5Z", fill: "#f4fbf6" })] }));
}
export function OfficialBrandMark({ size }) {
    return _jsx(BoltMark, { size: size });
}
export function OfficialBrandName() {
    return _jsx("span", { style: { fontWeight: 500, fontSize: 13, whiteSpace: 'nowrap' }, children: "\u65B0\u578B\u914D\u7535\u7CFB\u7EDF\u6062\u590D\u667A\u80FD\u4F53" });
}
export function OfficialHeroMark({ size, className }) {
    return _jsx(BoltMark, { size: size + 12, className: className });
}
//# sourceMappingURL=Brand.js.map