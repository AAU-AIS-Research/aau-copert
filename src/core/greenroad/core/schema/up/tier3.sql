/**************************************************************************************************************************
 *
 * Functions
 *
 ***************************************************************************************************************************/
------------------------------------------------------------------------------------------------------
-- Calculate hot emission factors
------------------------------------------------------------------------------------------------------
create or replace function tier3.calc_hot_ef(
        alpha float,
        beta float,
        gamma float,
        delta float,
        epsilon float,
        zeta float,
        eta float,
        reduction_factor float,
        velocity float
    ) returns float as $$
select (
        alpha * velocity ^ 2 + beta * velocity + gamma + delta / velocity
    ) / (
        epsilon * velocity ^ 2 + zeta * velocity + eta
    ) * (1 - reduction_factor) as emission_factor
$$ language sql immutable;
