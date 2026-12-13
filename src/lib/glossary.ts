export interface GlossaryEntry {
  term: string;
  category: "Estrategia" | "Aerodinámica" | "Reglamento" | "Unidad de Potencia" | "Banderas FIA";
  summary: string;
  detail: string;
}

export const glossaryEntries: GlossaryEntry[] = [
  {
    term: "Aerodinámica activa",
    category: "Aerodinámica",
    summary:
      "Elementos móviles en el alerón delantero y trasero que ajustan su ángulo en recta y curva.",
    detail:
      "Permite reducir la resistencia al avance (drag) en las rectas y recuperar carga aerodinámica en las zonas de frenada y paso por curva.",
  },
  {
    term: "Aire limpio / Aire sucio",
    category: "Aerodinámica",
    summary:
      "Diferencia entre rodar sin turbulencias delante o seguir de cerca la estela de otro monoplaza.",
    detail:
      "El aire sucio reduce la carga aerodinámica del coche perseguidor, provoca subviraje y acelera el desgaste térmico de los neumáticos delanteros.",
  },
  {
    term: "Ápex (Vértice)",
    category: "Estrategia",
    summary:
      "Punto interior más cercano al piano dentro de una curva por donde pasa la trazada ideal.",
    detail:
      "Acertar el ápex permite maximizar la velocidad mínima y abrir gas antes a la salida hacia la siguiente recta.",
  },
  {
    term: "Bandera Amarilla / Doble Amarilla",
    category: "Banderas FIA",
    summary:
      "Señal de peligro en un sector de la pista; prohíbe adelantar.",
    detail:
      "Con bandera amarilla simple el piloto debe reducir la velocidad; con doble amarilla debe estar preparado para detenerse por completo debido a obstáculos o comisarios en pista.",
  },
  {
    term: "Bandera Azul",
    category: "Banderas FIA",
    summary:
      "Indica a un piloto rezagado que un coche más rápido está a punto de doblarle.",
    detail:
      "El piloto debe facilitar el adelantamiento en cuanto sea seguro. Ignorar tres banderas azules consecutivas conlleva una sanción de los comisarios.",
  },
  {
    term: "Bandera Negra y Naranja",
    category: "Banderas FIA",
    summary:
      "Orden obligatoria de entrar a boxes por daños mecánicos peligrosos en el monoplaza.",
    detail:
      "Se muestra junto al dorsal del piloto cuando una pieza suelta o fuga representa un riesgo para el propio coche o el resto de la parrilla.",
  },
  {
    term: "Bandera Roja",
    category: "Banderas FIA",
    summary:
      "Suspensión inmediata de la sesión o carrera por accidente grave, barreras dañadas o lluvia extrema.",
    detail:
      "Todos los coches deben reducir drásticamente la velocidad y dirigirse al pit lane siguiendo las indicaciones de Dirección de Carrera.",
  },
  {
    term: "Blistering (Ampollas)",
    category: "Estrategia",
    summary:
      "Sobrecalentamiento interno de la goma que genera burbujas y desprendimientos en la banda de rodadura.",
    detail:
      "Suele aparecer en curvas rápidas con cargas laterales altas y obliga a gestionar el ritmo o adelantar la parada en boxes.",
  },
  {
    term: "Carga aerodinámica (Downforce)",
    category: "Aerodinámica",
    summary:
      "Fuerza vertical hacia abajo generada por los alerones, el suelo y el difusor.",
    detail:
      "A mayor carga aerodinámica, mayor agarre y velocidad en curva, a costa de una mayor resistencia al aire en recta.",
  },
  {
    term: "Degradación térmica",
    category: "Estrategia",
    summary:
      "Pérdida de rendimiento del neumático por exceso de temperatura más allá de su ventana óptima.",
    detail:
      "A diferencia del desgaste físico de goma, puede recuperarse parcialmente levantando el ritmo o buscando aire limpio.",
  },
  {
    term: "Delta (Tiempo Delta)",
    category: "Reglamento",
    summary:
      "Referencia de tiempo en el volante que el piloto debe respetar bajo Virtual Safety Car o vueltas de regreso.",
    detail:
      "Si el delta se vuelve negativo respecto al mínimo impuesto por la FIA, el piloto se expone a una penalización por exceso de velocidad en neutralización.",
  },
  {
    term: "Derecho de Revisión (Right of Review)",
    category: "Reglamento",
    summary:
      "Recurso reglamentario que permite a un equipo pedir a la FIA reabrir una decisión ya tomada.",
    detail:
      "Para ser admitido, el equipo debe presentar un elemento nuevo, significativo y relevante que no estuviera disponible en el momento del fallo original.",
  },
  {
    term: "Difusor",
    category: "Aerodinámica",
    summary:
      "Canalización ascendente en la parte trasera del suelo que acelera el flujo de aire.",
    detail:
      "Al expandir el aire bajo el coche, crea una zona de baja presión que succiona el monoplaza contra el asfalto sin generar tanto drag como un alerón.",
  },
  {
    term: "Drag (Resistencia aerodinámica)",
    category: "Aerodinámica",
    summary:
      "Fuerza que se opone al avance del monoplaza a través del aire.",
    detail:
      "En circuitos de rectas largas como Monza o Bakú, los equipos recortan sus alerones para minimizar el drag y ganar velocidad punta.",
  },
  {
    term: "Efecto suelo",
    category: "Aerodinámica",
    summary:
      "Generación principal de carga aerodinámica mediante túneles Venturi bajo el piso del coche.",
    detail:
      "Permite conseguir agarre con menor estela turbulenta que los alerones convencionales, facilitando las persecuciones cercanas.",
  },
  {
    term: "Graining",
    category: "Estrategia",
    summary:
      "Desgarro superficial de la goma fría cuando desliza sobre el asfalto y forma virutas adheridas al neumático.",
    detail:
      "Es habitual en pistas frías o recién asfaltadas; si el piloto cuida el neumático durante varias vueltas, el graining puede limpiarse.",
  },
  {
    term: "Halo",
    category: "Reglamento",
    summary:
      "Estructura de titanio sobre el habitáculo diseñada para proteger la cabeza del piloto ante impactos.",
    detail:
      "Introducido obligatoriamente en 2018, ha demostrado su eficacia salvando vidas frente a piezas voladoras y colisiones entre monoplazas.",
  },
  {
    term: "Marbles (Canicas de goma)",
    category: "Estrategia",
    summary:
      "Restos de caucho desprendidos que se acumulan fuera de la trazada ideal.",
    detail:
      "Pisar los marbles al intentar un adelantamiento por el exterior reduce drásticamente el agarre durante las curvas siguientes.",
  },
  {
    term: "MGU-K",
    category: "Unidad de Potencia",
    summary:
      "Unidad generadora-motora cinética conectada al cigüeñal que recupera energía en frenada.",
    detail:
      "Transforma la energía cinética de la desaceleración en electricidad para la batería y la entrega de vuelta como potencia adicional en aceleración.",
  },
  {
    term: "Overcut",
    category: "Estrategia",
    summary:
      "Estrategia opuesta al undercut: mantenerse en pista más vueltas antes de parar en boxes.",
    detail:
      "Funciona cuando el piloto en pista tiene aire limpio y logra vueltas rápidas mientras el rival que ya paró sufre tráfico o tarda en calentar sus gomas nuevas.",
  },
  {
    term: "Parc Fermé (Parque Cerrado)",
    category: "Reglamento",
    summary:
      "Régimen reglamentario que congela la configuración mecánica y aerodinámica del coche.",
    detail:
      "Entra en vigor al inicio de la clasificación; realizar cambios no autorizados después obliga a salir desde el pit lane.",
  },
  {
    term: "Pit Window (Ventana de parada)",
    category: "Estrategia",
    summary:
      "Rango de vueltas óptimo calculado por los estrategas para realizar el cambio de neumáticos.",
    detail:
      "Se define cruzando la degradación estimada del compuesto actual, el tiempo perdido en el pit lane y el tráfico proyectado al salir.",
  },
  {
    term: "Porpoising (Marsopeo)",
    category: "Aerodinámica",
    summary:
      "Rebote vertical rítmico del monoplaza a alta velocidad por pérdida repentina de succión bajo el suelo.",
    detail:
      "Cuando el piso toca o se acerca demasiado al asfalto, el flujo se bloquea, la carga cae, el coche sube y el ciclo vuelve a repetirse.",
  },
  {
    term: "Safety Car / Virtual Safety Car (VSC)",
    category: "Reglamento",
    summary:
      "Protocolos de neutralización para proteger a los comisarios ante incidentes en pista.",
    detail:
      "El Safety Car real agrupa a la parrilla detrás del coche de seguridad; el VSC mantiene las distancias obligando a todos a respetar un tiempo delta.",
  },
  {
    term: "Slipstream (Rebufo)",
    category: "Aerodinámica",
    summary:
      "Aprovechamiento del túnel de baja presión detrás de otro coche para ganar velocidad punta.",
    detail:
      "Es clave en clasificación y rectas largas para completar adelantamientos antes de la zona de frenada.",
  },
  {
    term: "Sprint (Carrera corta)",
    category: "Reglamento",
    summary:
      "Carrera de aproximadamente 100 km disputada el sábado en fines de semana seleccionados.",
    detail:
      "Otorga puntos a los ocho primeros clasificados y cuenta con su propia sesión clasificatoria independiente (Sprint Qualifying).",
  },
  {
    term: "Stint (Relevo)",
    category: "Estrategia",
    summary:
      "Tramo de carrera comprendido entre la salida y una parada en boxes, o entre dos paradas consecutivas.",
    detail:
      "La gestión de cada stint determina si un equipo puede ir a una o dos paradas sin comprometer el ritmo final.",
  },
  {
    term: "Superlicencia FIA",
    category: "Reglamento",
    summary:
      "Licencia obligatoria emitida por la FIA para poder competir en Grandes Premios de Fórmula 1.",
    detail:
      "Requiere acumular 40 puntos en categorías formativas durante tres temporadas y renovar anualmente con una tasa base más un importe por punto sumado.",
  },
  {
    term: "Telemetría",
    category: "Unidad de Potencia",
    summary:
      "Transmisión en tiempo real de cientos de canales de datos desde los sensores del coche al muro de boxes.",
    detail:
      "Permite analizar velocidad, acelerador, presión de frenado, temperaturas de neumáticos y estado de la unidad de potencia en cada metro del circuito.",
  },
  {
    term: "Undercut",
    category: "Estrategia",
    summary:
      "Parar en boxes una o dos vueltas antes que el rival directo para ganarle la posición en pista.",
    detail:
      "Aprovecha el agarre inmediato del neumático nuevo para marcar un sector veloz mientras el adversario sigue rodando con goma gastada.",
  },
];
