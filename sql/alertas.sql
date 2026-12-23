-- Obras que acabarán por encima del umbral, primero las que más dinero cuestan.
SELECT obra, isla, tipo, estado, presupuesto, coste_previsto, desvio_eur, desvio_pct
FROM obras_prevision
WHERE desvio_pct > $umbral
ORDER BY desvio_eur DESC;
