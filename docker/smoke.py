#!/usr/bin/python3
"""Independent offline tiny FastQC checks; all writes use a fresh temporary root."""
import argparse
import bz2
import gzip
from pathlib import Path
import shutil
import subprocess
import struct
import tempfile
import zipfile
import zlib


def bam_fixture():
    header = b'@HD\tVN:1.6\tSO:unsorted\n@SQ\tSN:chr1\tLN:1000\n'
    payload = b'BAM\x01' + struct.pack('<i', len(header)) + header + struct.pack('<ii', 1, 5) + b'chr1\0' + struct.pack('<i', 1000)
    for i in range(120):
        name = f'r{i}'.encode() + b'\0'
        core = struct.pack('<iiIIiiii', 0, 0, (4681 << 16) | (60 << 8) | len(name), 1, 40, -1, -1, 0)
        block = core + name + struct.pack('<I', 40 << 4) + b'\x12\x48' * 10 + bytes([40]) * 40
        payload += struct.pack('<i', len(block)) + block
    def bgzf(data):
        compressor = zlib.compressobj(wbits=-15)
        compressed = compressor.compress(data) + compressor.flush()
        return bytes.fromhex('1f8b08040000000000ff060042430200') + struct.pack('<H', len(compressed) + 25) + compressed + struct.pack('<II', zlib.crc32(data), len(data))
    return bgzf(payload) + bgzf(b'')


def check(mode):
    with tempfile.TemporaryDirectory(prefix='taf-fastqc-') as temp:
        root = Path(temp)
        out = root / 'out'
        out.mkdir()
        data = ''.join(f'@r{i}\n' + 'ACGT' * (10 + i % 3) + '\n+\n' + 'I' * (40 + 4 * (i % 3)) + '\n' for i in range(120))
        reads = root / 'reads.fastq'
        reads.write_text(data)
        options = []
        stdin = None
        expected = 120
        if mode == 'errors':
            for args in (['--unknown'], ['--outdir'], ['missing.fastq'], ['--threads', '-1', str(reads)], ['--min_length', '100', '--max_length', '10', str(reads)]):
                result = subprocess.run(['fastqc', *args], capture_output=True, text=True, timeout=20)
                assert result.returncode != 0, args
            print('PASS errors')
            return
        if mode in ('gzip', 'bzip2'):
            compressor, suffix = (gzip.compress, '.gz') if mode == 'gzip' else (bz2.compress, '.bz2')
            reads = root / ('reads.fastq' + suffix)
            # 两个独立压缩成员；特意在非记录边界分开。
            encoded = data.encode()
            reads.write_bytes(compressor(encoded[:len(encoded)//2]) + compressor(encoded[len(encoded)//2:]))
        elif mode == 'sam':
            reads = root / 'reads.sam'
            reads.write_text('@HD\tVN:1.6\tSO:unsorted\n@SQ\tSN:chr1\tLN:1000\n' + ''.join(f'r{i}\t0\tchr1\t1\t60\t40M\t*\t0\t0\t' + 'ACGT'*10 + '\t' + 'I'*40 + '\n' for i in range(120)))
            options = ['--format', 'sam']
        elif mode == 'bam':
            reads = root / 'reads.bam'
            reads.write_bytes(bam_fixture())
            options = ['--format', 'bam']
        elif mode == 'filter':
            options = ['--min_length', '44', '--max_length', '44']
            expected = 40
        elif mode == 'empty':
            options = ['--min_length', '100']
            expected = 0
        elif mode == 'phred64':
            options = ['--phred64']
        elif mode == 'png':
            options = ['--png']
        elif mode == 'extract':
            options = ['--extract', '--delete']
        elif mode == 'stdin':
            reads = 'stdin:reads.fastq'
            stdin = data
            options = ['--format', 'fastq']
        elif mode == 'config':
            for name, upstream in [('adapters', 'adapter_list'), ('contaminants', 'contaminant_list'), ('limits', 'limits')]:
                path = root / (name + '.txt')
                shutil.copyfile('/opt/FastQC/Configuration/' + upstream + '.txt', path)
                path.chmod(0o444)
                options.extend(['--' + name, str(path)])
            options.extend(['--nogroup', '--dup_length', '20', '--memory', '256', '--threads', '1', '--dir', str(root)])
        command = ['fastqc', '--quiet', '--outdir', str(out)] + options + [str(reads)]
        result = subprocess.run(command, input=stdin, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=70)
        assert result.returncode == 0, (command, result.returncode, result.stderr)
        html = (out/'reads_fastqc.html').read_text()
        assert 'FastQC Report' in html
        archive = out/'reads_fastqc.zip'
        if mode == 'extract':
            assert not archive.exists()
            metrics = (out/'reads_fastqc/fastqc_data.txt').read_text()
        else:
            with zipfile.ZipFile(archive) as zipped:
                metrics = zipped.read('reads_fastqc/fastqc_data.txt').decode()
                assert b'Basic Statistics' in zipped.read('reads_fastqc/summary.txt')
                assert zipped.testzip() is None
        assert '##FastQC\t0.13.0\n' in metrics
        assert f'Total Sequences\t{expected}\n' in metrics, metrics[:1000]
        if expected:
            quality = '9.0' if mode == 'phred64' else '40.0'
            quality_module = metrics.split('>>Per base sequence quality\t')[1].split('>>END_MODULE')[0]
            assert '\n1\t' + quality + '\t' in quality_module, quality_module
        if mode == 'filter':
            assert 'Sequence length\t44\n' in metrics
        if mode == 'png':
            assert 'data:image/svg+xml' not in html and 'data:image/png' in html
        elif expected:
            assert 'data:image/svg+xml' in html
        print('PASS', mode)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['fastq', 'gzip', 'bzip2', 'sam', 'bam', 'filter', 'empty', 'phred64', 'png', 'extract', 'stdin', 'config', 'errors'])
    check(parser.parse_args().mode)
