using System.Security.Cryptography;
using System.Text;
using InvoiceService.Services;
using Microsoft.Extensions.Configuration;
using Xunit;

namespace InvoiceService.Tests;

public class LocalAesPdfProtectorTests
{
    private static LocalAesPdfProtector Create(string key = "test-key-123")
    {
        var config = new ConfigurationBuilder()
            .AddInMemoryCollection(new Dictionary<string, string?>
            {
                ["LOCAL_DEV_ENC_KEY"] = key
            })
            .Build();

        return new LocalAesPdfProtector(config);
    }

    private static readonly byte[] SamplePdf = Encoding.UTF8.GetBytes("%PDF-1.4 fake invoice content");

    [Fact]
    public async Task EncryptThenDecrypt_ReturnsOriginalBytes()
    {
        var protector = Create();

        var encrypted = await protector.ProtectAsync(SamplePdf);
        var decrypted = await protector.UnprotectAsync(encrypted);

        Assert.Equal(SamplePdf, decrypted);
    }

    [Fact]
    public async Task EncryptedOutput_DiffersFromOriginal()
    {
        var protector = Create();

        var encrypted = await protector.ProtectAsync(SamplePdf);

        Assert.NotEqual(SamplePdf, encrypted);
        Assert.True(protector.IsEncrypted);
    }

    [Fact]
    public async Task SamePdfEncryptedTwice_GivesDifferentOutput()
    {
        var protector = Create();

        var first = await protector.ProtectAsync(SamplePdf);
        var second = await protector.ProtectAsync(SamplePdf);

        Assert.NotEqual(first, second);   // random nonce each time
    }

    [Fact]
    public async Task TamperedFile_FailsToDecrypt()
    {
        var protector = Create();
        var encrypted = await protector.ProtectAsync(SamplePdf);

        encrypted[^1] ^= 0xFF;   // change the last byte

        await Assert.ThrowsAnyAsync<CryptographicException>(
            () => protector.UnprotectAsync(encrypted));
    }

    [Fact]
    public async Task WrongKey_FailsToDecrypt()
    {
        var encrypted = await Create("key-one").ProtectAsync(SamplePdf);

        await Assert.ThrowsAnyAsync<CryptographicException>(
            () => Create("key-two").UnprotectAsync(encrypted));
    }
}