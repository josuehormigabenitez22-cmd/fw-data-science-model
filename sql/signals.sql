-- The two honest signals behind the model, checked with plain SQL.
-- model_table is outputs/model_table.csv (one row per active client on the cutoff).
-- Run them with: pixi run signals


-- Signal 1: do the clients with a monthly contract leave more?
-- The churn rate of each group is the mean of se_fue, as a percentage.
SELECT
  contrato_mensual,
  COUNT(*) AS clientes,
  ROUND(AVG(se_fue) * 100, 1) AS tasa_baja_pct
FROM model_table
GROUP BY contrato_mensual
ORDER BY contrato_mensual;


-- Signal 2: do the clients who leave call support more before leaving?
-- n_tickets only counts jan-mar, so every ticket is from before the churn.
SELECT
  se_fue,
  COUNT(*) AS clientes,
  ROUND(AVG(n_tickets), 1) AS media_tickets
FROM model_table
GROUP BY se_fue
ORDER BY se_fue;
