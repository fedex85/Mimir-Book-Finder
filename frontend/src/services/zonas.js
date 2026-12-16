// Zonas para "Dónde encontrarlo cerca". Para añadir otra comunidad, se añade una entrada aquí.
// Enlaces comprobados a mano en diciembre de 2026. Datos de bibliotecas tomados del directorio
// oficial de la Red de Bibliotecas de Asturias (DIRECTORIO_BIBLIOTECAS). Los horarios pueden cambiar.
const DIRECTORIO_BIBLIOTECAS = "https://absysbs.asturias.es/opacbp/imag/ba_directorio.pdf";

const ASTURIAS = {
  // El catálogo usa sesiones: no admite enlace directo a una búsqueda.
  bibliotecas: { nombre: "Red de Bibliotecas de Asturias", url: "https://absysbs.asturias.es/opacbp/", directorio: DIRECTORIO_BIBLIOTECAS },
  ebiblio: { nombre: "eBiblio Asturias", buscar: (q) => `https://asturias.ebiblio.es/resources?q=${q}` },
};

export const ZONAS = [
  {
    id: "oviedo", nombre: "Oviedo", region: "Asturias", ...ASTURIAS,
    biblioteca: {
      nombre: "Biblioteca de Asturias «Ramón Pérez de Ayala»",
      corto: { es: "la Pérez de Ayala", en: "Pérez de Ayala library" },
      direccion: "Plaza Daoíz y Velarde, 11, 33009 Oviedo",
      telefono: "985 21 80 95",
      horario: {
        es: ["Lunes a viernes: 8:30 a 21:00", "Sábados: 10:00 a 14:00 y 16:00 a 20:00", "Domingos y festivos: 10:00 a 14:00"],
        en: ["Monday to Friday: 8:30 to 21:00", "Saturday: 10:00 to 14:00 and 16:00 to 20:00", "Sundays and holidays: 10:00 to 14:00"],
      },
    },
  },
  {
    id: "gijon", nombre: "Gijón", region: "Asturias", ...ASTURIAS,
    biblioteca: {
      nombre: "Biblioteca Pública «Jovellanos»",
      corto: { es: "la Jovellanos", en: "Jovellanos library" },
      direccion: "Calle Jovellanos, 23, 33206 Gijón",
      telefono: "985 34 32 66",
      horario: {
        es: ["Lunes a viernes: 9:00 a 21:00", "Sábados: 10:00 a 14:00 y 16:00 a 20:00", "Domingos y festivos: 10:00 a 14:00"],
        en: ["Monday to Friday: 9:00 to 21:00", "Saturday: 10:00 to 14:00 and 16:00 to 20:00", "Sundays and holidays: 10:00 to 14:00"],
      },
    },
  },
  {
    id: "aviles", nombre: "Avilés", region: "Asturias", ...ASTURIAS,
    biblioteca: {
      nombre: "Biblioteca Municipal «Bances Candamo»",
      corto: { es: "la Bances Candamo", en: "Bances Candamo library" },
      direccion: "Plaza Álvarez Acebal, 2, 33402 Avilés",
      telefono: "985 51 04 39",
      horario: {
        es: ["Lunes a sábado: 9:00 a 21:00", "Domingos y festivos: 9:00 a 14:00"],
        en: ["Monday to Saturday: 9:00 to 21:00", "Sundays and holidays: 9:00 to 14:00"],
      },
    },
  },
  { id: "espana", nombre: null, region: null }, // nombre traducido en la interfaz ("restoEspana")
];

export const ZONA_POR_DEFECTO = "oviedo";

export const mapaDe = (direccion) =>
  `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(direccion)}`;
