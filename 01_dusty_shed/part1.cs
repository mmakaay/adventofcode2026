#!/usr/bin/env dotnet

using System;
using System.Collections.Generic;
using System.Linq;

var parts = ReadPartList();
var mostCommon3 = GetMostCommon3(parts);
var result = ComputeResult(mostCommon3);

Console.WriteLine(result);

static IEnumerable<long> ReadPartList()
{
    string? line;
    while ((line = Console.ReadLine()) is not null)
    {
        if (!string.IsNullOrWhiteSpace(line))
            yield return long.Parse(line);
    }
}

static List<long> GetMostCommon3(IEnumerable<long> parts) =>
    parts
        .GroupBy(p => p)
        .OrderByDescending(g => g.Count())
        .Take(3)
        .Select(g => g.Key)
        .ToList();

static long ComputeResult(IEnumerable<long> parts) =>
    parts.Aggregate((a, b) => a * b);   
