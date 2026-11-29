import html2canvas from "html2canvas";
import { jsPDF } from "jspdf";

async function ready() { if ((document as any).fonts?.ready) await (document as any).fonts.ready; }
export function clippedPages(root: HTMLElement): number[] {
  return Array.from(root.querySelectorAll<HTMLElement>(".a4")).map((el, i) => (el.scrollHeight > el.clientHeight + 2 ? i + 1 : 0)).filter(Boolean);
}
export async function exportPDF(root: HTMLElement, filename: string) {
  await ready();
  const pdf = new jsPDF({ unit: "mm", format: "a4", compress: true });
  const pages = Array.from(root.querySelectorAll<HTMLElement>(".a4"));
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
export function downloadText(filename: string, text: string, mime = "text/csv") {
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], { type: mime })); a.download = filename; a.click();
}
