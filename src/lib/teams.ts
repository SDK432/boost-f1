export interface TeamProfile {
  name: string;
  base: string;
  powerUnit: string;
  accentHex: string;
  summary: string;
}

export const teamProfiles: Record<string, TeamProfile> = {
  Mercedes: {
    name: "Mercedes",
    base: "Brackley, Reino Unido",
    powerUnit: "Mercedes",
    accentHex: "#00D2BE",
    summary:
      "Campeón de Constructores y Pilotos en 2026 bajo la nueva normativa técnica, con Andrea Kimi Antonelli y George Russell.",
  },
  Ferrari: {
    name: "Ferrari",
    base: "Maranello, Italia",
    powerUnit: "Ferrari",
    accentHex: "#DC0000",
    summary:
      "Subcampeón de Constructores 2026 con Lewis Hamilton y Charles Leclerc, combinando solidez de chasis con desarrollo invernal de motor.",
  },
  "Red Bull": {
    name: "Red Bull",
    base: "Milton Keynes, Reino Unido",
    powerUnit: "Red Bull Ford",
    accentHex: "#FCD700",
    summary:
      "Tercero en el Mundial de Constructores 2026 con Max Verstappen e Isack Hadjar estrenando la unidad de potencia propia.",
  },
  McLaren: {
    name: "McLaren",
    base: "Woking, Reino Unido",
    powerUnit: "Mercedes",
    accentHex: "#FF6B00",
    summary:
      "Cuarto en Constructores 2026 a un solo punto de Red Bull (484 a 485) con la dupla formada por Lando Norris y Oscar Piastri.",
  },
  "Racing Bulls": {
    name: "Racing Bulls",
    base: "Faenza, Italia",
    powerUnit: "Red Bull Ford",
    accentHex: "#3B82F6",
    summary:
      "Lideró la zona media en 2026 finalizando en el quinto puesto de Constructores con Liam Lawson y Arvid Lindblad.",
  },
  Alpine: {
    name: "Alpine",
    base: "Enstone, Reino Unido",
    powerUnit: "Mercedes",
    accentHex: "#FF87BC",
    summary:
      "Sexto en el campeonato 2026 tras adoptar unidades de potencia cliente Mercedes junto a Pierre Gasly y Franco Colapinto.",
  },
  Haas: {
    name: "Haas",
    base: "Kannapolis, EE. UU. / Banbury, R. U.",
    powerUnit: "Ferrari",
    accentHex: "#E10600",
    summary:
      "Séptima plaza de Constructores en 2026 sumando puntos constantes con Oliver Bearman y Esteban Ocon.",
  },
  Audi: {
    name: "Audi",
    base: "Hinwil, Suiza / Neuburg, Alemania",
    powerUnit: "Audi",
    accentHex: "#E10600",
    summary:
      "Debutó como equipo oficial de fábrica en 2026 con Gabriel Bortoleto y Nico Hülkenberg, sumando 29 puntos en su primer año.",
  },
  Williams: {
    name: "Williams",
    base: "Grove, Reino Unido",
    powerUnit: "Mercedes",
    accentHex: "#00A0DE",
    summary:
      "Noveno en 2026 con Carlos Sainz y Alexander Albon, enfocado en consolidar su reconstrucción técnica de cara a 2027.",
  },
  "Aston Martin": {
    name: "Aston Martin",
    base: "Silverstone, Reino Unido",
    powerUnit: "Honda",
    accentHex: "#00A88F",
    summary:
      "Inició su alianza oficial con Honda en 2026 junto a Fernando Alonso y Lance Stroll mientras reestructura su cúpula técnica para 2027.",
  },
  Cadillac: {
    name: "Cadillac",
    base: "Silverstone, R. U. / EE. UU.",
    powerUnit: "Ferrari",
    accentHex: "#D4AF37",
    summary:
      "Undécima escudería de la parrilla desde 2026 con la experiencia de Valtteri Bottas y Sergio Pérez en su temporada inaugural.",
  },
};
