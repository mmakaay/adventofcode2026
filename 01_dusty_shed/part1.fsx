#!/usr/bin/env -S dotnet fsi

open System

let readPartList () : seq<int64> =
    Seq.initInfinite (fun _ -> Console.ReadLine())
    |> Seq.takeWhile (isNull >> not)
    |> Seq.filter (String.IsNullOrWhiteSpace >> not)
    |> Seq.map int64

let getMostCommon3 (parts: seq<int64>) : int64 list =
    parts
    |> Seq.countBy id
    |> Seq.sortByDescending snd
    |> Seq.truncate 3
    |> Seq.map fst
    |> List.ofSeq

let computeResult (parts: int64 list) : int64 =
    List.reduce (*) parts

readPartList ()
|> getMostCommon3
|> computeResult
|> printfn "%d"
