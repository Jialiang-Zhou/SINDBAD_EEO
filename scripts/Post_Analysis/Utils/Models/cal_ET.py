### These scripts are used to calculate ET related variables
import numpy as np

def cal_ET_params(Ta, patm):
    """
    Inputs:
    # Air temperature, deg C
    # Atmospheric pressure, kPa

    Outputs:
    # Δ, λ, γ
    """

    Ta = np.float64(Ta)
    patm = np.float64(patm)
    
    # the slope of the saturated vapor pressure‐temperature curve
    Δ = 4098 * (0.6108 * np.exp(17.27 * Ta / (Ta + 237.3))) / ((Ta + 237.3) ** 2)  # kPa K-1
    # dynamic latent heat of vapourization of water
    λ = 2.501 - 0.002361 * Ta  # MJ kg-1
    # psychrometric constant
    γ = 0.00163 * patm / λ  # kPa K-1

    return Δ, λ, γ


def cal_resistance(LAI, f_ws, f_SW, f_airT_day, f_VPD, PFT=1):
    ### Parameters
    c_p = 1.013 * 1e-03
    ρ = 1.293
    k_von = 0.41
    zow = 0.005
    Fw = 5000
    zw = 10.0
    k_extinction = 0.5
    z_0g = 0.020
    r_ss_min = 50
    r_ss_max = 5000
    R_sc = 100
    r_cs_max = 5000
    Tmin = 0
    Topt = 25
    Tmax = 40
    Rgas = 0.008314
    k_Temp = 0.0016
    
    ### PFT specific parameters
    LAI_max = 5.5
    w_max = 0.001
    h_c_min = 17
    h_c_max = 17
    k_VPD = 0.25
    z_0g = 0.02
    r_cs_min = 125
    Cr = 0.45

    U_w = np.float64(f_ws) # m s-1
    LAI = np.float64(LAI)

    z_b = 0.334 * Fw ** 0.875 * zow ** 0.125

    w = w_max if PFT <= 8 else w_max * (1 - np.exp(-Cr * LAI))
    h_c = h_c_min + (h_c_max - h_c_min) * LAI / LAI_max if LAI_max != 0 else 0
    z_a = h_c + 2.0
    
    z_0c = np.where(h_c <= 1, 0.13 * h_c, np.where(h_c < 10, 0.139 * h_c - 0.009 * h_c ** 2, 0.05 * h_c))
    C_d = np.where(h_c > 0, ((-1 + np.exp(0.909 - 3.03 * z_0c / h_c)) ** 4) / 4, 1.4 / 1000)
    d_0 = np.where(LAI >= 4, h_c - z_0c / 0.3, 1.1 * h_c * np.log(1 + (C_d * LAI) ** 0.25))
    d_p = 0.63 * h_c
    z_0 = np.minimum(0.3 * (h_c - d_0), z_0g + 0.3 * h_c * (C_d * LAI) ** 0.5)
    Z_0 = 0.13 * h_c
    
    U_a = U_w * np.log(z_b / zow) / np.log(z_b / z_0) / np.log(zw / zow) * np.log((z_a - d_0) / z_0)
    U_h = U_w * np.log(z_b / zow) / np.log(z_b / z_0) / np.log(zw / zow) * np.log((h_c - d_0) / z_0)
    
    U_star = k_von * U_a / np.log((z_a - d_0) / z_0)
    K_h = k_von * U_star * (h_c - d_0)
    
    n = np.where(h_c <= 1, 2.5, np.where(h_c < 10, 2.306 + 0.194 * h_c, 4.25))
    
    ra_s = h_c * np.exp(n) / n / K_h * (np.exp(-n * z_0g / h_c) - np.exp(-n * (Z_0 + d_p) / h_c))
    ra_a = 1 / k_von / U_star * np.log((z_a - d_0) / (h_c - d_0)) + h_c / n / K_h * (np.exp(n * (1 - (Z_0 + d_p) / h_c)) - 1)
    
    r_b = 100 / n * (w / U_h) ** 0.5 / (1 - np.exp(-n / 2))
    ra_c = r_b / 2 / LAI
    ra_c = np.where(LAI == 0, 0, ra_c)
    
    # no water stress on evaporation
    rs_s_p = r_ss_min

    f_SW = np.float64(f_SW)
    R_solar = f_SW * 1e6 / 86400
    f = 0.55 * 2 * (R_solar / (86400 * 1e-6)) / (R_sc * LAI)
    f1_Rs = (f + r_cs_min / r_cs_max) / (f + 1)
    
    T = np.float64(f_airT_day)
    f2_T = np.where((Tmin < T) & (T < Tmax), 1 - k_Temp * (Topt - T) ** 2, 0)
    
    VPD = np.float64(f_VPD)
    f3_VPD = np.where(VPD < 4, 1 - k_VPD * VPD, 0)
    
    F_s = 0.3 * LAI + 1.2

    # also no water stress on transpiration
    rs_c_p = r_cs_min * F_s / (LAI * f1_Rs * f2_T * f3_VPD)
    rs_c_p = np.clip(rs_c_p, r_cs_min, r_cs_max)
    if np.isscalar(rs_c_p):
        rs_c_p = r_cs_max if np.isinf(rs_c_p) else rs_c_p
    else:
        rs_c_p[np.isinf(rs_c_p)] = r_cs_max

    return ra_a, ra_c, ra_s, rs_s_p, rs_c_p


def cal_PET_PT(Rn, Ta, patm):

    """
    Calculate potential evapotranspiration (PET) using Priestley-Taylor equation.

    Inputs:
    # Rn, net radiation, MJ m−2 d−1

    Outputs:
    # PET, potential evapotranspiration, mm d-1
    
    """

    PT_alpha = 1.26

    Δ, λ, γ = cal_ET_params(Ta, patm)

    G = 0 # no soil heat at long-term temporal scale

    PET = PT_alpha * (Δ / (Δ + γ)) * (Rn - G) / λ ## mm day-1
    
    return PET

def cal_PET_SW(f_VPD, f_rn, f_airT_day, f_ws, f_SW, f_psurf_day, LAI):

    """
    Calculate potential evapotranspiration (PET) using Shuttleworth-Wallace Dual-Source equation.

    Inputs:
    # temporal scale: day-length, like 3 day, 5 days, 7 days, 15 days
    # daily climatic forcing
    # daily LAI forcing

    Outputs:
    # potential transpiration at different temporal scale.
    """
    k_extinction = 0.5
    rho = 1.293
    c_p = 1.013 * 1e-03

    # Vapor Pressure Deficit, kPa
    VPD = np.float64(f_VPD)
    # net radiation, MJ m-2 d-1
    Rn = np.float64(f_rn)
    # the net radiation flux into the soil surface, MJ m-2 d-1
    R_n_s = Rn * np.exp(-k_extinction * LAI)
    # soil heat, MJ m-2 d-1
    soil_heat = 0
    
    # Δ, λ, γ = cal_model_params(params, forcing, land, helpers)
    Δ, λ, γ = cal_ET_params(f_airT_day, f_psurf_day)
    
    ra_a, ra_c, ra_s, rs_s_p, rs_c_p = cal_resistance(LAI, f_ws, f_SW, f_airT_day, f_VPD, PFT=1)
    
    R = Rn - soil_heat

    PMs_p = (Δ * R + (rho * c_p * 24 * 3600 * VPD - Δ * ra_s * (Rn - R_n_s)) / (ra_a + ra_s)) / (Δ + γ * (1 + (rs_s_p / (ra_a + ra_s))))
    PMc_p = (Δ * R + (rho * c_p * 24 * 3600 * VPD - Δ * ra_c * R_n_s) / (ra_a + ra_c)) / (Δ + γ * (1 + (rs_c_p / (ra_a + ra_c))))
    
    Ra = (Δ + γ) * ra_a
    Rs = (Δ + γ) * ra_s + γ * rs_s_p
    Rc = (Δ + γ) * ra_c + γ * rs_c_p
    Cs = 1 / (1 + Rs * Ra / (Rc * (Rs + Ra)))
    Cc = 1 / (1 + Rc * Ra / (Rs * (Rc + Ra)))

    PE = Cs * PMs_p / λ
    PE = max(PE, 0)
    
    PT = Cc * PMc_p / λ
    PT = max(PT, 0)

    PET = PE + PT
    
    return PET, PE, PT