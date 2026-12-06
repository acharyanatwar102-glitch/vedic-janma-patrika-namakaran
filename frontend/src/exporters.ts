import html2canvas from "html2canvas";
import { jsPDF } from "jspdf";

async function ready() { if ((document as any).fonts?.ready) await (document as any).fonts.ready; }
const visiblePages = (root: HTMLElement) => Array.from(root.querySelectorAll<HTMLElement>(".a4")).filter((el) => el.style.display !== "none");
export function clippedPages(root: HTMLElement): number[] {
  return visiblePages(root).map((el, i) => (el.scrollHeight > el.clientHeight + 2 ? i + 1 : 0)).filter(Boolean);
}
export async function exportPDF(root: HTMLElement, filename: string) {
  await ready();
  const pdf = new jsPDF({ unit: "mm", format: "a4", compress: true });
  const pages = visiblePages(root);
  for (let i = 0; i < pages.length; i++) {
    const canvas = await html2canvas(pages[i], { scale: 2, useCORS: true, backgroundColor: "#FDF5E6" });
    if (i > 0) pdf.addPage();
    pdf.addImage(canvas.toDataURL("image/jpeg", 0.95), "JPEG", 0, 0, 210, 297);
  }
  pdf.save(filename);
}
export async function exportPNG(el: HTMLElement, filename: string, scale = 3) {
  await ready();
  const canvas = await html2canvas(el, { scale, useCORS: true, backgroundColor: null });
  const a = document.createElement("a"); a.href = canvas.toDataURL("image/png"); a.download = filename; a.click();
}
/** One element -> one PDF page. `format`: "a4", "a5" or [widthMm, heightMm]; landscape is chosen automatically when width > height. */
export async function exportElementPDF(el: HTMLElement, filename: string, format: "a4" | "a5" | [number, number] = "a5") {
  await ready();
  const canvas = await html2canvas(el, { scale: 3, useCORS: true, backgroundColor: "#FDF5E6" });
  const mm: [number, number] = format === "a4" ? [210, 297] : format === "a5" ? [148, 210] : format;
  const pdf = new jsPDF({ unit: "mm", format: [Math.min(mm[0], mm[1]), Math.max(mm[0], mm[1])], orientation: mm[0] > mm[1] ? "landscape" : "portrait", compress: true });
  const w = pdf.internal.pageSize.getWidth(), h = pdf.internal.pageSize.getHeight();
  pdf.addImage(canvas.toDataURL("image/jpeg", 0.95), "JPEG", 0, 0, w, h);
  pdf.save(filename);
}
export function downloadText(filename: string, text: string, mime = "text/csv") {
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], { type: mime })); a.download = filename; a.click();
}
