# REPL-only loader for Sindbad on the shared StorNext depot.
#
# Why: cache files (compiled/v1.11/*/*.ji|.so) are rewritten by jobs running on other nodes
# (rename -> new inode). The first open() of such a file on this node can fail with
# "SystemError: opening file ... No such file or directory" because the node still holds stale
# metadata; the failed open refreshes it and the next open succeeds.
# Usage in the REPL (instead of `Pkg.precompile(); using Sindbad`):
#     include("/Net/Groups/BGI/scratch/jzhou/SINDBAD_JAMES/scripts/experimental_configuration/repl_load_sindbad.jl")

function _warm_cache_files(; retries = 5)
    n_files, n_retried = 0, 0
    for depot in DEPOT_PATH
        dir = joinpath(depot, "compiled", "v$(VERSION.major).$(VERSION.minor)")
        isdir(dir) || continue
        for pkg in readdir(dir; join = true)
            isdir(pkg) || continue
            files = try readdir(pkg; join = true) catch; String[] end
            for f in files
                (endswith(f, ".ji") || endswith(f, ".so")) || continue
                n_files += 1
                for attempt in 1:retries
                    try
                        close(open(f, "r"))
                        break
                    catch
                        n_retried += 1
                        sleep(0.1)
                    end
                end
            end
        end
    end
    @info "cache warm-up: opened $n_files files, $n_retried transient open failures retried"
end

function _load_with_retry(mod::Symbol; tries = 5)
    for i in 1:tries
        try
            Core.eval(Main, :(using $mod))
            return
        catch e
            i == tries && rethrow()
            @warn "using $mod failed (attempt $i), retrying" exception = (e isa LoadError ? e.error : e)
            sleep(1)
        end
    end
end

@time _warm_cache_files()
_load_with_retry(:Sindbad)
Base.retry_load_extensions()   # re-load extensions whose first load hit a stale file
@info "Sindbad loaded"
