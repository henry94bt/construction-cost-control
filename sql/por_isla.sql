-- El desvío se calcula sobre los totales: la media de porcentajes daría el mismo
-- peso a una reforma pequeña que a un parque eólico.
SELECT
    isla,
    count(*) AS obras,
    sum(presupuesto) AS presupuesto,
    sum(coste_previsto) AS coste_previsto,
    100 * (sum(coste_previsto) / sum(presupuesto) - 1) AS desvio_pct
FROM obras_prevision
GROUP BY isla
ORDER BY desvio_pct DESC;
