
function get_arg(args::Vector{String}, key::String, default::String)
    prefix = key * "="
    for arg in args
        if startswith(arg, prefix)
            return split(arg, "="; limit=2)[2]
        end
    end
    return default
end

function parse_bool_arg(args::Vector{String}, key::String, default::Bool)
    value = lowercase(get_arg(args, key, string(default)))
    value in ("true", "t", "1", "yes", "y") && return true
    value in ("false", "f", "0", "no", "n") && return false
    error("Cannot parse boolean argument $key=$value")
end

# list argument, e.g. --seeds=100,2000,30000 (comma or whitespace separated)
function get_list_arg(args::Vector{String}, key::String, default::String)
    return String.(split(get_arg(args, key, default), r"[\s,]+"; keepempty=false))
end

function optimization_config_path(exp_main::AbstractString)
    path = joinpath(SETTINGS_ROOT, "optimization_$(exp_main).json")
    isfile(path) && return path

    fallback = joinpath(SETTINGS_ROOT, "optimization.json")
    isfile(fallback) || error("Missing optimization config: $path and fallback $fallback")
    @warn "Optimization config not found, using fallback" exp_main path fallback
    return fallback
end

# ================================== using tools ==================================================
using Pkg

const MAIN_EXP = "SINDBAD_EEO_new"
const EXP_ROOT = "/Net/Groups/BGI/scratch/jzhou/SINDBAD/SINDBAD-EEO"
const DATA_ROOT = joinpath(EXP_ROOT, "data", "data_jzhou_EEO")
const SETTINGS_ROOT = joinpath(EXP_ROOT, "experimental_settings", MAIN_EXP)

### important settings to avoid duplicate library loading issues.
pop!(ENV, "LD_LIBRARY_PATH", nothing)
ENV["JULIA_NUM_PRECOMPILE_TASKS"] = "1"
ENV["JULIA_DEPOT_PATH"] = "/Net/Groups/BGI/scratch/jzhou/julia_pkgs:"

Pkg.activate(EXP_ROOT);
using Revise
using Dates
using CMAEvolutionStrategy
include("/Net/Groups/BGI/scratch/jzhou/SINDBAD_JAMES/scripts/experimental_configuration/repl_load_sindbad.jl")

function parse_mixed_date(s::AbstractString)
    for fmt in (dateformat"yyyy-mm-dd",
                dateformat"dd/mm/yyyy",
                dateformat"yyyy/mm/dd")
        d = tryparse(Date, s, fmt)
        d !== nothing && return d
    end
    error("Cannot parse date: $s")
end

function fold_date(site_info, fold_num::Int, site_index::Int, prefix::String, boundary::String)
    column = Symbol("$(prefix)_fold_$(fold_num)_$(boundary)")
    column in propertynames(site_info) || error("Missing column $column in site info. Check --folds=$fold_num.")
    return parse_mixed_date(site_info[column][site_index])
end
parse_mixed_date(s::Date) = s
parse_mixed_date(s) = error("Cannot parse date from value: $s")

####################################################################################
# ================================== basic settings ========================================= 
parallelization_lib = "threads";
model_array_type    = "static_array";

# ================================== select sites =========================================
model_order_name    = lowercase(get_arg(ARGS, "--model_order", "eeo_new")); # standard is the PHS version; wroasted is the WROASTED version; EEO is the EEO version.
array_id            = parse(Int, get(ENV, "SLURM_ARRAY_TASK_ID", "10"));
site_info           = CSV.File(joinpath(DATA_ROOT, "Global_Sites_v1.4.csv"); header=true);
n_sites             = length(site_info);

# to avoid out of bounds error
if !(1 <= array_id <= n_sites)
    println("Array ID $array_id is outside the available site range 1:$n_sites")
    println("Exiting gracefully...")
    exit(0)
end

site_index          = array_id;
domain              = String(site_info.site[site_index]);
@show domain

# ================================== Configure seed number =========================================
# Obtain seed: RUN_TAG (= array job id of the main stage, passed by submit_all.sh so all
# stages of one submission share it) -> SLURM_ARRAY_JOB_ID -> default
folder_seed         = parse(Int, get(ENV, "RUN_TAG", get(ENV, "SLURM_ARRAY_JOB_ID", "100")));

# ================================== loop lists ====================================
seed_list           = parse.(Int, get_list_arg(ARGS, "--seeds", "30000"));
fold_list           = parse.(Int, get_list_arg(ARGS, "--folds", "1"));
time_scales         = parse.(Int, get_list_arg(ARGS, "--time_scales", "15"));
weight_eeos         = parse.(Float64, get_list_arg(ARGS, "--weights", "0.2"));

# check the lists once before the (long) loop starts
for (name, list) in (("--seeds", seed_list), ("--folds", fold_list))
    isempty(list) && error("$name is empty")
end

# ================================== get data =========================================
path_input          = joinpath(DATA_ROOT, "$(domain).1979.2017.daily.nc");
path_observation    = path_input;

# ================================== setting up the experiment ====================================
############ Common settings -- configuration files
forcing_config      = joinpath(SETTINGS_ROOT, "forcing_erai.json");
if model_order_name == "standard"
    sindbad_model_order = standard_sindbad_model
    experiment_json     = joinpath(SETTINGS_ROOT, "experiment.json");
    model_structure_config = joinpath(SETTINGS_ROOT, "model_structure.json");
elseif model_order_name == "wroasted"
    sindbad_model_order = standard_sindbad_model_WROASTED
    experiment_json     = joinpath(SETTINGS_ROOT, "experiment_WROASTED.json");
    model_structure_config = joinpath(SETTINGS_ROOT, "model_structure_WROASTED.json");
elseif model_order_name == "eeo"
    sindbad_model_order = standard_sindbad_model_EEO
    experiment_json     = joinpath(SETTINGS_ROOT, "experiment_EEO.json");
    model_structure_config = joinpath(SETTINGS_ROOT, "model_structure_EEO.json");
elseif model_order_name == "eeo_new"
    sindbad_model_order = standard_sindbad_model_EEO_new
    experiment_json     = joinpath(SETTINGS_ROOT, "experiment_EEO.json");
    model_structure_config = joinpath(SETTINGS_ROOT, "model_structure_EEO.json");
else
    error("Unknown --model_order=$(model_order_name). Use WROASTED, EEO, or standard.")
end
@info "Selected SINDBAD process order" model_order=model_order_name

########### Common settings -- experiment flags
begin_year          = "1979";
end_year            = "2017";
run_optimization    = true;
store_spinup        = false;
spinup_TEM          = true;
maxfevals           = 50000; # enough!
ftol                = 1e-10;
popsize             = 40;
stagnation          = 5000;
multi_threading     = true;
store_history       = true;

########### experiment specific settings
exp_name            = "flux_Coor";
optimization_config = optimization_config_path(exp_name);

# ================================== setting up the kfold & growing season ====================================
Fold                = true;
GS                  = false;
GS_month            = 5:9;

# ================================== setting up masked variables ====================================
select_var         = true;
flux_var           = ["evapotranspiration", "nee", "gpp", "reco"];
structure_var      = [];

println("="^100)
println("Main experiment setup  (", now(), ")")
println("  site               : $domain  (array_id = $array_id)")
println("  model_order        : $model_order_name")
println("  exp_name           : $exp_name   folder_seed = $folder_seed")
println("  experiment_json    : $experiment_json")
println("  optimization_config: $optimization_config")
println("  seeds              : $seed_list")
println("  folds              : $fold_list")
println("  maxfevals          : $maxfevals   popsize = $popsize")
println("  threads            : $(Threads.nthreads())")
println("="^100)
flush(stdout)

# ================================== one configuration ====================================
# returns :done or :skipped
function run_main_config(seeds_num::Int, fold_num::Int, time_scale::Int, weight_eeo::Float64)

    exp_folder          = "$(exp_name)_$(folder_seed)_TS$(time_scale)_WEIGHT$(weight_eeo)_$(seeds_num)_fold$(fold_num)";
    path_output         = joinpath(EXP_ROOT, "Simulation", MAIN_EXP, exp_name, exp_folder);
    println("  path_output: $path_output")
    flush(stdout)

    # ---------------- kfold ----------------
    flux_fold_start     = fold_date(site_info, fold_num, site_index, "flux", "start");
    flux_fold_end       = fold_date(site_info, fold_num, site_index, "flux", "end");

    # ---------------- optimizer ----------------
    optimization_algorithm = (;
        method="CMAEvolutionStrategyCMAES",
        options=(;
            maxfevals=maxfevals,
            maxiter=10000000,
            ftol=ftol,
            multi_threading=multi_threading,
            stagnation=stagnation,
            seed=seeds_num,
            # parallel_evaluation=false,
            popsize=popsize,
        ),
        package="CMAEvolutionStrategy"
    );

    # default setting in experiment_json will be replaced by the "replace_info"
    replace_info = Dict("experiment.basics.time.date_begin" => begin_year * "-01-01",
        "experiment.basics.time.date_end" => end_year * "-12-31",
        "experiment.basics.time.select_var" => select_var,
        "experiment.basics.time.fold" => Fold,
        "experiment.basics.time.flux_fold_start" => flux_fold_start,
        "experiment.basics.time.flux_fold_end" => flux_fold_end,
        "experiment.basics.time.flux_var" => flux_var,
        "experiment.basics.time.structure_var" => structure_var,
        "experiment.basics.time.GS" => GS,
        "experiment.basics.time.GS_month" => GS_month,
        "experiment.basics.exp" => exp_folder,
        "experiment.basics.config_files.forcing" => forcing_config,
        "experiment.basics.config_files.optimization" => optimization_config,
        "experiment.basics.config_files.model_structure" => model_structure_config,
        "experiment.basics.domain" => domain,
        "experiment.basics.name" => exp_name,
        "experiment.flags.run_optimization" => run_optimization,
        "experiment.flags.calc_cost" => true,
        "experiment.flags.catch_model_errors" => false,
        "experiment.flags.spinup_TEM" => spinup_TEM,
        "experiment.flags.debug_model" => false,
        "experiment.flags.store_spinup" => store_spinup,
        "experiment.flags.store_history" => store_history,
        "experiment.model_output.path" => path_output,
        "experiment.model_output.format" => "nc",
        "experiment.model_output.save_single_file" => true,
        "experiment.exe_rules.parallelization" => parallelization_lib,
        "experiment.exe_rules.model_array_type" => model_array_type,
        "model_structure.sindbad_models" => sindbad_model_order,
        "forcing.default_forcing.data_path" => path_input,
        "optimization.observations.default_observation.data_path" => path_observation,
        "optimization.optimization_cost_threaded" => true,
        "optimization.subset_model_output" => false,
        "optimization.algorithm_optimization" => optimization_algorithm,
        "optimization.observations.variables.MaxProfit.cost_options.cost_weight" => weight_eeo,
        "optimization.observations.variables.MaxProfit.cost_options.time_scale" => time_scale,
        "optimization.observations.variables.Coordination.cost_options.cost_weight" => weight_eeo,
        "optimization.observations.variables.Coordination.cost_options.time_scale" => time_scale,
    );

    # ================================== simple test ==================================================
    # @time info = getExperimentInfo(experiment_json; replace_info=replace_info);
    # info.models.sindbad_models # it records the order of sindbad model, so I can use it to switch model order in the future.

    # ================================== cost ==================================================
    # @time output_cost = runExperimentCost(experiment_json; replace_info=deepcopy(replace_info));

    # ================================== forward run ==================================================
    println("  >>> default ..."); flush(stdout)
    @time output_default = runExperimentForward(experiment_json; replace_info=deepcopy(replace_info));

    # ================================== optimization =================================================
    println("  >>> optimization ..."); flush(stdout)
    @time out_opti      = runExperimentOpti(experiment_json; replace_info=deepcopy(replace_info));

    return :done
end

# ================================== main loop ====================================
configs = [(seed, fold, time_scale, weight_eeo) for seed in seed_list
                        for fold in fold_list
                        for time_scale in time_scales
                        for weight_eeo in weight_eeos]
n_configs  = length(configs)
run_status = Pair{String,String}[]

for (k, (seed, fold, time_scale, weight_eeo)) in enumerate(configs)
    tag = "seed=$seed fold=$fold time_scale=$time_scale weight_eeo=$weight_eeo model_order=$model_order_name exp_name=$exp_name"
    println()
    println("#"^100)
    println("[$k/$n_configs] site $domain (array_id $array_id) | $tag | start $(now())")
    println("#"^100)
    flush(stdout)

    t0 = time()
    result = try
        string(run_main_config(seed, fold, time_scale, weight_eeo))
    catch err
        println("[$k/$n_configs] FAILED: $tag")
        showerror(stdout, err, catch_backtrace())
        println()
        "failed"
    end
    push!(run_status, tag => result)
    println("[$k/$n_configs] $result | $tag | $(round((time() - t0) / 60; digits=1)) min | end $(now())")
    flush(stdout)
    GC.gc()
end

println()
println("="^100)
println("Summary for site $domain (array_id $array_id), finished $(now())")
for (k, (tag, result)) in enumerate(run_status)
    println("  [$k/$n_configs] $(rpad(result, 8)) $tag")
end
println("="^100)
flush(stdout)

# non-zero exit code so that SLURM marks the task as failed if any configuration failed
any(s -> s.second == "failed", run_status) && exit(1)
