-- Una obra a medias siempre ha gastado menos que su presupuesto: eso no es un
-- ahorro. Se compara el presupuesto con lo que costará si sigue a este ritmo.
CREATE OR REPLACE VIEW obras_prevision AS
SELECT
    *,
    gasto / avance AS coste_previsto,
    gasto / avance - presupuesto AS desvio_eur,
    100 * (gasto / avance / presupuesto - 1) AS desvio_pct
FROM obras
WHERE avance > 0;
